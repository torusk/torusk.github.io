#!/usr/bin/env python3
"""
src/content/posts/*.md 内の https://torus-lab.com/wp-content/uploads/... 画像URLを
public/images/wp/ にローカル保存し、Markdown内のURLをローカルパス (/images/wp/...) に書き換えるスクリプト。
"""

import hashlib
import re
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import quote, urlparse, urlunparse

ROOT_DIR = Path(__file__).resolve().parent.parent
POSTS_DIR = ROOT_DIR / "src" / "content" / "posts"
IMAGES_DIR = ROOT_DIR / "public" / "images" / "wp"

IMG_URL_RE = re.compile(r"https?://torus-lab\.com/wp-content/uploads/[^\s\"')>]+")


def local_name(url: str) -> str:
    parsed = urlparse(url)
    rel = parsed.path.split("/wp-content/uploads/", 1)[-1]
    safe = re.sub(r"[^a-zA-Z0-9._-]", "_", rel)
    if len(safe) > 120:
        ext = Path(safe).suffix or ".jpg"
        digest = hashlib.sha1(url.encode("utf-8")).hexdigest()[:12]
        safe = f"{digest}{ext}"
    return safe


def download(url: str, dest: Path) -> bool:
    if dest.exists() and dest.stat().st_size > 0:
        return True
    parsed = urlparse(url)
    safe_url = urlunparse(parsed._replace(path=quote(parsed.path, safe="/%:@")))
    req = urllib.request.Request(
        safe_url,
        headers={"User-Agent": "Mozilla/5.0 (compatible; TorusLabMigrator/1.0)"},
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = resp.read()
        dest.write_bytes(data)
        return True
    except Exception as e:
        print(f"  [WARN] ダウンロード失敗: {url} ({e})")
        return False


def main():
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    md_files = sorted(POSTS_DIR.glob("*.md"))
    urls = set()
    for p in md_files:
        text = p.read_text(encoding="utf-8")
        urls.update(IMG_URL_RE.findall(text))

    print(f"対象画像URL: {len(urls)} 件")
    url_map = {}
    ok = 0
    for idx, url in enumerate(sorted(urls), 1):
        fname = local_name(url)
        dest = IMAGES_DIR / fname
        if download(url, dest):
            url_map[url] = f"/images/wp/{fname}"
            ok += 1
        if idx % 20 == 0 or idx == len(urls):
            print(f"  進捗: {idx}/{len(urls)} (成功 {ok})")

    replaced_files = 0
    for p in md_files:
        text = p.read_text(encoding="utf-8")
        new_text = text
        for old_url, new_path in url_map.items():
            if old_url in new_text:
                new_text = new_text.replace(old_url, new_path)
        if new_text != text:
            p.write_text(new_text, encoding="utf-8")
            replaced_files += 1

    print(f"完了！ 保存成功: {ok}/{len(urls)} 件 / 書き換え記事: {replaced_files} 件")


if __name__ == "__main__":
    main()
