# Torus Lab — 脱WordPress / AI最適化 静的ブログ

`https://torus-lab.com` の全65記事を WordPress から完全救出し、**サーバー代ゼロ（ドメイン代のみ）** で運用できるようにした Astro 製静的サイトです。

## 特徴

- **データベース・PHP・セキュリティ更新ゼロ**（GitHub Pages / Cloudflare Pages / Vercel 等の無料枠で公開可能）
- **AI検索・エージェント最適化を標準搭載**
  - `/llms.txt`（ビルド時に全記事のインデックスを自動生成）
  - `/posts/<slug>.md`（各記事のノイズゼロ Markdown 原本を直接配信）
  - 構造化データ（JSON-LD `Article` / `WebSite`）
- **軽量・シンプルなモダンUI**（SWELL らしい白ベースの清潔感・自動目次・カテゴリ・高速クライアント検索）
- **手動商品カードコンポーネント**（`src/components/ProductCard.astro` — Pochipp 風の Amazon / 楽天ボタン）
- **完全バックアップ済み**: `wp-backup/` に WordPress の生 JSON、`public/images/wp/` にローカル画像を保存

## ローカルで動かす手順

```bash
cd ~/Desktop/torus-lab-site
npm install
npm run dev
```

ブラウザで `http://localhost:4321` を開くと確認できます。

## 新しい記事の追加方法

`src/content/posts/` に `my-new-post.md` を作成して、以下のように書きます：

```markdown
---
title: "記事タイトル"
description: "1行の要約（AI検索・OGP用）"
pubDate: "2026-12-20"
categories: ["AI関係"]
tags: ["Astro", "Gemini"]
draft: false
---

## 見出し

本文を Markdown で書きます。
```

保存して GitHub へ push すれば、自動ビルド＆公開できます。

## ビルド確認

```bash
npm run build
npm run preview
```

## 今後のおすすめ運用

1. **ConoHa の自動更新 OFF**（期限: `2027-01-02`）
2. このフォルダを GitHub リポジトリに push
3. **GitHub Pages**（完全無料）または **Cloudflare Pages**（無料枠）に接続して公開
4. ドメイン（`torus-lab.com` または新規ドメイン）を向けるだけ！
