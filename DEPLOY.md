# GitHub Pages 公開手順（無料運用）

このサイトは **GitHub Pages（完全無料）** で公開できるよう設定済みです。  
`.github/workflows/deploy.yml` が入っているため、`main` ブランチへ `git push` するたびに自動でビルド＆公開されます。

※`wp-backup/`（WordPress の生 JSON バックアップ）は `.gitignore` で除外してあるので、公開リポジトリには上がりません。

---

## 1. GitHub リポジトリを作って push（一番おすすめの構成）

独自ドメインを設定する前でも **ルート URL（`/`）でそのまま完全動作** するよう、リポジトリ名は **`torusk.github.io`** にするのがおすすめです。

1. GitHub にログインし、新しい **Public** リポジトリを作成
   - Repository name: `torusk.github.io`
   - README / `.gitignore` は追加せず空のまま作成
2. ターミナルで以下を実行：
   ```bash
   cd ~/Desktop/torus-lab-site
   git add .
   git commit -m "Initial Astro site with ConoHa migration post"
   git remote add origin https://github.com/torusk/torusk.github.io.git
   git push -u origin main
   ```
3. GitHub リポジトリの **Settings → Pages** を開き、**Build and deployment → Source** を **`GitHub Actions`** に変更
4. **Actions** タブで `Deploy to GitHub Pages` が緑チェックになれば、`https://torusk.github.io/` で公開完了！

---

## 2. 独自ドメインを紐づける場合（任意）

`torus-lab.com` を移管して使い続ける場合、または新しいドメインを取得した場合の手順です。

1. `public/CNAME` ファイルを作成し、中身にドメイン名だけを書く（例：`torus-lab.com`）
2. 変更を `git add / commit / push` する
3. ドメイン管理会社（ムームードメイン・Cloudflare Registrar 等）の DNS 設定で、以下の **A レコード 4 本** を追加する（`@` / ルートドメイン向け）：
   ```
   185.199.108.153
   185.199.109.153
   185.199.110.153
   185.199.111.153
   ```
4. GitHub リポジトリの **Settings → Pages** で **Custom domain** にドメイン名を入力して保存
5. DNS 反映後、**Enforce HTTPS** にチェックを入れれば無料 SSL 化も完了

*(新規ドメインに変える場合は、`src/consts.ts` の `SITE.url` と `astro.config.mjs` の `site` も新ドメインに書き換えてください)*

---

## 3. 今後の記事追加・ランキング変更

- **新しい記事を書く**：`src/content/posts/<slug>.md` を追加
- **トップ上部でピックアップしたい記事**：フロントマターに `pinned: true` を追加
- **右サイドバーの人気記事 1〜8 位を変更**：`src/consts.ts` の `POPULAR_SLUGS` 配列を並べ替える
- **公開する**：
  ```bash
  cd ~/Desktop/torus-lab-site
  git add .
  git commit -m "Add new post"
  git push
  ```
  数分後に自動で本番反映され、`/llms.txt`・`/posts/<slug>.md`・`/rss.xml` も同時更新されます。
