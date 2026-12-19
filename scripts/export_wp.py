#!/usr/bin/env python3
"""
torus-lab.com の WordPress REST API から全記事・カテゴリ・固定ページを取得し、
Astro 用の Markdown (Content Collections) と生JSONバックアップとして保存するスクリプト。
標準ライブラリのみで動作。
"""

import html
import json
import os
import re
import ssl
import sys
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

BASE_URL = "https://torus-lab.com"
API_BASE = f"{BASE_URL}/wp-json/wp/v2"
ROOT_DIR = Path(__file__).resolve().parent.parent
BACKUP_DIR = ROOT_DIR / "wp-backup"
POSTS_DIR = ROOT_DIR / "src" / "content" / "posts"
IMAGES_DIR = ROOT_DIR / "public" / "images" / "wp"


def fetch_json(url: str):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; TorusLabMigrator/1.0)",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        headers = dict(resp.info())
        data = json.loads(resp.read().decode("utf-8"))
        return data, headers


def fetch_all(endpoint: str, extra_params: str = ""):
    items = []
    page = 1
    while True:
        sep = "&" if "?" in endpoint else "?"
        url = f"{API_BASE}/{endpoint}{sep}per_page=100&page={page}{extra_params}"
        try:
            data, headers = fetch_json(url)
        except urllib.error.HTTPError as e:
            if e.code == 400 and page > 1:
                break
            raise
        if not data:
            break
        items.extend(data)
        total_pages = int(
            headers.get("X-WP-TotalPages")
            or headers.get("x-wp-totalpages")
            or "1"
        )
        if page >= total_pages:
            break
        page += 1
    return items


def strip_tags(raw_html: str) -> str:
    text = re.sub(r"<script[\s\S]*?</script>", "", raw_html, flags=re.I)
    text = re.sub(r"<style[\s\S]*?</style>", "", text, flags=re.I)
    text = re.sub(r"<[^>]+>", "", text)
    return html.unescape(text).strip()


def html_to_markdown(raw_html: str) -> str:
    """WordPress / SWELL の記事 HTML をクリーンな Markdown に変換する。"""
    s = raw_html

    # 不要な装飾・コメント・スクリプト削除
    s = re.sub(r"<!--[\s\S]*?-->", "", s)
    s = re.sub(r"<script[\s\S]*?</script>", "", s, flags=re.I)
    s = re.sub(r"<style[\s\S]*?</style>", "", s, flags=re.I)

    # SWELL 目次コンテナがあれば除去（Astro側で自動生成するため）
    s = re.sub(
        r'<div[^>]*class="[^"]*p-toc[^"]*"[^>]*>[\s\S]*?</div>\s*</div>',
        "",
        s,
        flags=re.I,
    )

    # コードブロック <pre><code>...</code></pre>
    code_blocks = []

    def save_code_block(match):
        inner = match.group(1)
        lang_match = re.search(r'class="[^"]*language-([a-zA-Z0-9_+-]+)', inner)
        lang = lang_match.group(1) if lang_match else ""
        code = strip_tags(inner)
        token = f"\n\n__CODE_BLOCK_{len(code_blocks)}__\n\n"
        code_blocks.append(f"```{lang}\n{code}\n```")
        return token

    s = re.sub(r"<pre[^>]*>([\s\S]*?)</pre>", save_code_block, s, flags=re.I)

    # インラインコード
    s = re.sub(
        r"<code[^>]*>([\s\S]*?)</code>",
        lambda m: f"`{html.unescape(strip_tags(m.group(1)))}`",
        s,
        flags=re.I,
    )

    # 見出し
    for level in range(1, 7):
        s = re.sub(
            rf"<h{level}[^>]*>([\s\S]*?)</h{level}>",
            lambda m, lv=level: f"\n\n{'#' * lv} {strip_tags(m.group(1))}\n\n",
            s,
            flags=re.I,
        )

    # 画像（figcaption 付き figure を先に処理）
    def convert_img(match):
        tag = match.group(0)
        src_m = re.search(r'(?:data-src|src)="([^"]+)"', tag, flags=re.I)
        alt_m = re.search(r'alt="([^"]*)"', tag, flags=re.I)
        if not src_m:
            return ""
        src = html.unescape(src_m.group(1))
        if src.startswith("data:image"):
            src_real = re.search(r'data-src="([^"]+)"', tag, flags=re.I)
            if src_real:
                src = html.unescape(src_real.group(1))
            else:
                return ""
        alt = html.unescape(alt_m.group(1)) if alt_m else ""
        return f"\n\n![{alt}]({src})\n\n"

    s = re.sub(r"<img[^>]+>", convert_img, s, flags=re.I)

    # リンク
    def convert_link(match):
        href = html.unescape(match.group(1))
        inner = strip_tags(match.group(2))
        if not inner:
            return match.group(2)
        if not href or href.startswith("javascript:"):
            return inner
        return f"[{inner}]({href})"

    s = re.sub(r'<a[^>]+href="([^"]*)"[^>]*>([\s\S]*?)</a>', convert_link, s, flags=re.I)

    # 強調
    s = re.sub(
        r"<(?:strong|b)[^>]*>([\s\S]*?)</(?:strong|b)>",
        lambda m: f"**{m.group(1).strip()}**" if m.group(1).strip() else "",
        s,
        flags=re.I,
    )
    s = re.sub(
        r"<(?:em|i)[^>]*>([\s\S]*?)</(?:em|i)>",
        lambda m: f"*{m.group(1).strip()}*" if m.group(1).strip() else "",
        s,
        flags=re.I,
    )

    # テーブル簡易変換
    def convert_table(match):
        table_html = match.group(1)
        rows = re.findall(r"<tr[^>]*>([\s\S]*?)</tr>", table_html, flags=re.I)
        if not rows:
            return ""
        md_rows = []
        for idx, row in enumerate(rows):
            cells = re.findall(r"<(?:th|td)[^>]*>([\s\S]*?)</(?:th|td)>", row, flags=re.I)
            clean_cells = [strip_tags(c).replace("\n", " ").replace("|", "\\|") for c in cells]
            if not clean_cells:
                continue
            md_rows.append("| " + " | ".join(clean_cells) + " |")
            if idx == 0:
                md_rows.append("| " + " | ".join(["---"] * len(clean_cells)) + " |")
        return "\n\n" + "\n".join(md_rows) + "\n\n"

    s = re.sub(r"<table[^>]*>([\s\S]*?)</table>", convert_table, s, flags=re.I)

    # リスト
    s = re.sub(
        r"<li[^>]*>([\s\S]*?)</li>",
        lambda m: f"- {re.sub(r'\\s+', ' ', m.group(1)).strip()}\n",
        s,
        flags=re.I,
    )
    s = re.sub(r"</?(?:ul|ol)[^>]*>", "\n\n", s, flags=re.I)

    # 引用
    def convert_blockquote(match):
        inner = match.group(1)
        lines = [line.strip() for line in strip_tags(inner).splitlines() if line.strip()]
        return "\n\n" + "\n".join(f"> {line}" for line in lines) + "\n\n"

    s = re.sub(r"<blockquote[^>]*>([\s\S]*?)</blockquote>", convert_blockquote, s, flags=re.I)

    # 改行・段落・区切り線
    s = re.sub(r"<br\s*/?>", "\n", s, flags=re.I)
    s = re.sub(r"<hr\s*/?>", "\n\n---\n\n", s, flags=re.I)
    s = re.sub(r"</p>", "\n\n", s, flags=re.I)
    s = re.sub(r"</(?:div|section|article|figure|figcaption)>", "\n", s, flags=re.I)

    # 残りのHTMLタグを除去
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s)

    # コードブロックを復元
    for idx, block in enumerate(code_blocks):
        s = s.replace(f"__CODE_BLOCK_{idx}__", block)

    # 空行整形
    s = re.sub(r"[ \t]+\n", "\n", s)
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s.strip()


def yaml_escape(text: str) -> str:
    return json.dumps(text, ensure_ascii=False)


def main():
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    POSTS_DIR.mkdir(parents=True, exist_ok=True)

    print("1/3 カテゴリ・タグ・固定ページを取得中...")
    categories = fetch_all("categories")
    tags = fetch_all("tags")
    pages = fetch_all("pages")

    cat_map = {c["id"]: c["name"] for c in categories}
    tag_map = {t["id"]: t["name"] for t in tags}

    (BACKUP_DIR / "categories.json").write_text(
        json.dumps(categories, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (BACKUP_DIR / "tags.json").write_text(
        json.dumps(tags, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (BACKUP_DIR / "pages.json").write_text(
        json.dumps(pages, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    print("2/3 全記事（_embed付き）を取得中...")
    posts = fetch_all("posts", "&_embed=1")
    (BACKUP_DIR / "posts.json").write_text(
        json.dumps(posts, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"   取得記事数: {len(posts)} 件")

    print("3/3 Markdown 変換中...")
    for post in posts:
        slug = post.get("slug") or f"post-{post['id']}"
        title = html.unescape(strip_tags(post["title"]["rendered"]))
        pub_date = post.get("date", "")[:10]
        mod_date = post.get("modified", "")[:10]
        excerpt_raw = strip_tags(post.get("excerpt", {}).get("rendered", ""))
        description = re.sub(r"\s+", " ", excerpt_raw)[:160]

        post_cats = [cat_map.get(cid, "") for cid in post.get("categories", [])]
        post_cats = [c for c in post_cats if c]
        post_tags = [tag_map.get(tid, "") for tid in post.get("tags", [])]
        post_tags = [t for t in post_tags if t]

        featured_url = ""
        embedded = post.get("_embedded", {})
        media_list = embedded.get("wp:featuredmedia", [])
        if media_list and isinstance(media_list, list):
            featured_url = media_list[0].get("source_url", "") or ""

        body_md = html_to_markdown(post["content"]["rendered"])

        fm_lines = [
            "---",
            f"title: {yaml_escape(title)}",
            f"description: {yaml_escape(description)}",
            f"pubDate: {yaml_escape(pub_date)}",
            f"updatedDate: {yaml_escape(mod_date)}",
            f"wpId: {post['id']}",
            f"originalUrl: {yaml_escape(post.get('link', ''))}",
            f"categories: {json.dumps(post_cats, ensure_ascii=False)}",
            f"tags: {json.dumps(post_tags, ensure_ascii=False)}",
        ]
        if featured_url:
            fm_lines.append(f"heroImage: {yaml_escape(featured_url)}")
        fm_lines.append("draft: false")
        fm_lines.append("---")

        content = "\n".join(fm_lines) + "\n\n" + body_md + "\n"
        # ファイル名に安全でない文字があれば置換
        safe_slug = re.sub(r"[^a-zA-Z0-9_-]", "-", slug).strip("-") or f"post-{post['id']}"
        out_path = POSTS_DIR / f"{safe_slug}.md"
        out_path.write_text(content, encoding="utf-8")

    print(f"完了！ 保存先: {POSTS_DIR}")
    print(f"生バックアップ: {BACKUP_DIR}")
    print(f"カテゴリ一覧: {', '.join(cat_map.values())}")


if __name__ == "__main__":
    main()
