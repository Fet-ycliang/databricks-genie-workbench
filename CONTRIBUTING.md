# 參與 Genie Workbench 貢獻

Genie Workbench 由 Databricks Field Engineering 維護。此 repository 為公開，任何人都可以閱讀、fork 及學習，但**目前僅接受 Databricks 員工提交的 pull request**。如果您是 Databricks FE 並希望參與，我們非常歡迎——請從這裡開始。

我們根據 [Genie Workbench Roadmap](https://github.com/orgs/databricks-solutions/projects/10/views/3) 規劃工作。貢獻流程從此開始：**挑選 issue、認領它、交付它。**

## 認領 Issue

1. 瀏覽 [Roadmap board](https://github.com/orgs/databricks-solutions/projects/10/views/3)。
2. 選擇尚未指派的開放 issue。
3. 透過 Assignees 側邊欄**指派給自己**。這表示您正在處理它，避免他人重複投入。
4. 如果您想先確認範圍或做法，請在 issue 留言，或在 Slack 的 **#genie-workbench** 留言。

如果開始處理後發現無法完成，請取消指派給自己，讓其他人可以接手。

## 分支與 PR

- **分支名稱：** `feature/<issue-#>-short-desc` — 例如 `feature/141-contributing-rewrite`。
- **PR 標題：** 一句描述性句子——無需特定前綴。例如 `Rewrite CONTRIBUTING.md for board-first flow`。
- **PR 描述：** 連結 issue (`Closes #141`)、摘要變更，並註明測試內容。沒有本機開發伺服器——請透過 `./scripts/deploy.sh` 對已部署的工作區進行測試。
- **目標分支：** `main`。

## 提議新內容

尚未在 board 上？有兩個選項：

- **小型想法或問題：** 在 Slack 的 **#genie-workbench** 提出。
- **具體功能要求：** 開啟 [功能要求](../../issues/new?template=feature_request.md)。核心貢獻者會臨時進行分類。結果可能是：
  - **加入 Roadmap** — 我們計畫處理；issue 會加入 board。
  - **接受但未排程** — 要求合理，但尚無計畫。歡迎提交 PR；否則會在有餘力時處理。
  - **拒絕** — 留言說明原因後關閉。

## 回報錯誤

請使用 [GitHub Issues](../../issues/new?template=bug_report.md) 回報錯誤。

> **請勿在 issue 中包含敏感資訊。** 這是公開 repository。絕不包含客戶名稱、工作區 URL、存取權杖或任何可識別客戶的資料。

如果錯誤涉及客戶環境，或包含無法公開分享的詳細資訊，請改在 Slack 的 **#genie-workbench** 回報。

請包含：
- 清楚描述問題
- 重現步驟
- 預期行為與實際行為
- 瀏覽器與工作區區域（不要提供 URL）

## 開發設定

1. 複製 repository：
   ```bash
   git clone https://github.com/databricks-solutions/databricks-genie-workbench.git
   cd databricks-genie-workbench
   ```

2. 安裝相依項目：
   ```bash
   uv sync --frozen
   cd frontend && npm ci
   ```

3. 首次設定（使用您的工作區設定建立 `.env.deploy`）：
   ```bash
   ./scripts/install.sh
   ```

完整架構與環境變數參考請參閱 [README](README.md)。

## Pull Request 流程

1. 從 `main` 建立 `feature/<issue-#>-short-desc` 分支。
2. 以清楚、具描述性的提交進行變更。
3. 執行測試套件：
   ```bash
   ./scripts/test.sh
   ```
4. 部署到真實 Databricks 工作區並進行測試：
   ```bash
   ./scripts/deploy.sh
   ```
5. 開啟 PR，連結您認領的 issue、描述變更，並註明測試內容。
6. 處理審查意見。

## 社群

如有問題、討論、敏感錯誤回報或一般意見，請加入 Slack 的 **#genie-workbench**。

## 安全性

如要回報安全性漏洞，請參閱 [SECURITY.md](SECURITY.md)。

## 授權

提交貢獻即表示您同意，您的貢獻將依與本專案相同的條款授權。請參閱 [LICENSE.md](LICENSE.md)。
