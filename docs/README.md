# Genie Workbench 文件網站

Docusaurus 3 文件網站，提供 Genie Workbench 文件並採用 Databricks 品牌樣式
（Tailwind + DM Sans/Mono，預設深色主題）。

## 本機開發

```bash
cd docs
npm install      # first time
npm start        # dev server at http://localhost:3000/databricks-genie-workbench/
npm run build    # production build into ./build
npm run serve    # serve the production build locally
```

## 部署

GitHub Pages 從 `gh-pages` 分支提供網站（位於儲存庫 Settings → Pages 的
「Deploy from a branch」）。目前沒有 CI 工作流程——必須手動將建置後的網站推送至
`gh-pages`：

```bash
cd docs
npm run build                                  # produces ./build
# push ./build to the gh-pages branch (e.g. with the `gh-pages` CLI,
# `docusaurus deploy`, or a manual git push of the build output)
```

建置輸出中的 `.nojekyll` 檔案會告知 Pages 原樣提供網站（不進行 Jekyll
處理）。

## 結構

- `docs/` — 內容，分為 `getting-started/`、`features/`、`platform/`、
  `reference/`。側邊欄會依此資料夾樹狀結構自動產生
  （`_category_.json` 設定各類別的標籤與順序）。
- `src/pages/index.tsx` — 自訂首頁（主視覺區塊與能力／角色卡片）。
- `src/components/` — 共用 React 元件（例如 `Button`）。
- `src/css/custom.css` — Databricks 色彩 token 與字型覆寫。
- `docusaurus.config.ts` — 網站設定、導覽列與外掛（Mermaid、搜尋、圖片縮放）。

Markdown 原始檔是從儲存庫頂層的 `docs/*.md` 移植而來。網站版本請參閱
`docs/docs/`。
