# Genie Workbench

Genie Workbench 是用於建立、評分及最佳化 Databricks Genie Spaces 的 Databricks App。它整合 FastAPI 後端、React/Vite 前端、Databricks On-Behalf-Of 驗證、Lakebase 持久性，以及 Genie Space Optimizer (GSO) 基準測試管線。

您可以用它來：

- 根據商務需求與 Unity Catalog 資料來源建立 Genie Spaces
- 透過即時規則式 IQ 掃描評分 Genie Space 品質
- 對現有空間套用快速修正
- 透過 Auto-Optimize 管線執行以基準測試驅動的最佳化
- 追蹤掃描歷程、已加星號的空間、工作階段及最佳化狀態

## 快速開始

建議使用 Databricks notebook 安裝程式。

### Databricks Notebook 安裝程式

1. 將此 repo 複製到 Databricks Git 資料夾。
2. 開啟 `notebooks/install.py`。
3. 設定 notebook widgets：
   - `app_name`
   - `catalog`
   - `warehouse_id`
   - `llm_model`
   - `lakebase_mode`
   - `lakebase_project_name`
4. 從頂端執行 notebook。

此 notebook 使用原生 notebook 的 `WorkspaceClient()` 驗證，在 `/Workspace/Users/<you>/.genie-workbench-deploy/<app-name>/app` 下建立產生的部署來源資料夾，在該處修補 `app.yaml`、佈建 UC/Lakebase/GSO 資源，並從該產生的來源部署 Databricks App。Git 資料夾維持不變。

如需 widget 詳細資訊、必要條件、Lakebase 行為、更新及疑難排解，請參閱[部署指南](docs/docs/getting-started/deployment-guide.md)。

### 本機終端機安裝程式

仍支援偏好以 CLI 部署之使用者的本機終端機路徑：

```bash
git clone <repo-url>
cd databricks-genie-workbench
databricks auth login --profile <workspace-profile>
./scripts/install.sh
```

後續的本機終端機更新：

```bash
./scripts/deploy.sh --update
```

請勿執行 `databricks bundle init`；此專案已包含 bundle 設定。

## 必要條件

Notebook 安裝程式：

- 已啟用 Apps 的 Databricks 工作區
- SQL Warehouse
- 具備建立 GSO schema 權限的 Unity Catalog
- 已將 repo 複製到 Databricks Git 資料夾
- 可執行 `%pip install` 的 Databricks compute

本機終端機安裝程式另需：

- Databricks CLI v0.297.2+
- Python 3.11+
- uv
- Node.js 與 npm

Auto-Optimize 需要在工作區啟用 MLflow Prompt Registry。Lakebase 為選用項目，但若未使用，掃描歷程、已加星號的空間及代理程式工作階段只會儲存在記憶體中。

### 安裝程式權限

安裝程式會建立 Databricks App、UC schema/volume/tables、Lakebase Autoscaling 專案、選用的 MLflow 實驗，以及由 Jobs 管理的最佳化工作，並將所有這些資源的權限授予 App 的服務主體。**大多數安裝人員需要相當於 workspace-admin 的權限。** 安裝程式至少需要：

- Apps 建立授權，以及對產生的 App 具備 `CAN_MANAGE`
- 對 SQL warehouse 具備 `CAN_USE`
- 對目標 catalog 具備 `USE CATALOG` + `CREATE SCHEMA`（以及授予 SP 所需的擁有權／`MANAGE`）
- 建立 Lakebase Autoscaling 專案並擁有其權限（以建立 Postgres 角色並執行資料庫 `GRANT`）
- 對 `databricks sync` 與 MLflow 實驗路徑具備工作區檔案寫入權限
- Jobs 建立授權，以及對 GSO 工作具備 `CAN_MANAGE`
- 對要授予 App SP 的任何 Genie Spaces 具備 `CAN_MANAGE`（選用步驟）
- Workspace admin 權限，以啟用 MLflow Prompt Registry（若尚未啟用）

完整授權清單請參閱[安裝程式權限](docs/docs/getting-started/deployment-guide.md#installer-permissions)及[驗證與權限](docs/docs/platform/authentication.md)。

## 文件

請從[簡介](docs/docs/getting-started/introduction.md)開始；正式文件是 [`docs/docs/`](docs/docs/) 下的 Docusaurus 網站。

常用參考資料：

- [部署指南](docs/docs/getting-started/deployment-guide.md)：notebook 與本機安裝程式流程、Lakebase 設定、更新、拆除
- [架構概觀](docs/docs/getting-started/architecture-overview.md)：後端、前端、持久性及部署設計
- [驗證與權限](docs/docs/platform/authentication.md)：OBO 與服務主體的行為及所需授權
- [Auto-Optimize](docs/docs/features/auto-optimize.md)：GSO 最佳化管線
- [操作指南](docs/docs/platform/operations.md)：Lakebase、MLflow、App 記錄及 GSO 工作操作
- [疑難排解](docs/docs/reference/troubleshooting.md)：常見安裝與執行階段失敗
- [環境變數](docs/docs/reference/environment-variables.md)：`app.yaml`、`.env.deploy` 及 notebook widget 變數流程

## 開發備註

此 App 僅在 Databricks Apps 上執行。請勿執行本機 `uvicorn` 伺服器來測試 App；OBO 驗證、Lakebase、App 資源及服務端點都是由 Databricks 管理的執行階段相依項目。

相依性鎖定檔是唯一依據，變更時應提交：

- `uv.lock`
- `packages/genie-space-optimizer/uv.lock`
- `frontend/package-lock.json`
- `packages/genie-space-optimizer/package-lock.json`

請勿手動編輯 `requirements.txt`。它由 `uv.lock` 產生，且會從 Databricks App 部署中排除，因此平台會根據 `pyproject.toml` 和 `uv.lock` 使用 `uv sync`。

## 協助

Databricks 支援不涵蓋此專案。如有問題或錯誤，請開啟 GitHub issue，團隊會盡力協助。

## 授權

&copy; 2025 Databricks, Inc. 保留所有權利。本 repository 中的原始碼依 Databricks License [https://databricks.com/db-license-source] 提供。所有包含或參照的第三方程式庫均受下列授權條款規範。

| 程式庫 | 描述 | 授權 | 來源 |
|---|---|---|---|
| asyncpg | 用於 asyncio 的快速 PostgreSQL 用戶端 | Apache-2.0 | https://pypi.org/project/asyncpg/ |
| class-variance-authority | CSS 類別名稱組合工具 | Apache-2.0 | https://github.com/joe-bell/cva |
| clsx | 建構 className 字串的工具 | MIT | https://github.com/lukeed/clsx |
| databricks-sdk | Python 版 Databricks SDK | Apache-2.0 | https://pypi.org/project/databricks-sdk/ |
| fastapi | 現代化非同步 API Web framework | MIT | https://pypi.org/project/fastapi/ |
| httpx | 非同步／同步 HTTP 用戶端 | BSD-3-Clause | https://pypi.org/project/httpx/ |
| lucide-react | React 圖示程式庫 | ISC | https://github.com/lucide-icons/lucide |
| mlflow | ML 實驗追蹤與模型登錄 | Apache-2.0 | https://pypi.org/project/mlflow/ |
| pandas | 資料操作與分析 | BSD-3-Clause | https://pypi.org/project/pandas/ |
| prism-react-renderer | 使用 Prism 的 React 語法醒目提示 | MIT | https://github.com/FormidableLabs/prism-react-renderer |
| psycopg | PostgreSQL 資料庫介面卡（v3） | LGPL-3.0 | https://pypi.org/project/psycopg/ |
| pydantic | 使用 Python 型別提示進行資料驗證 | MIT | https://pypi.org/project/pydantic/ |
| pydantic-settings | 使用 Pydantic 管理設定 | MIT | https://pypi.org/project/pydantic-settings/ |
| python-dotenv | 從 .env 檔案載入環境變數 | BSD-3-Clause | https://pypi.org/project/python-dotenv/ |
| pyyaml | YAML 剖析器與產生器 | MIT | https://pypi.org/project/PyYAML/ |
| react | 建構使用者介面的程式庫 | MIT | https://github.com/facebook/react |
| react-diff-viewer-continued | React 文字差異檢視元件 | MIT | https://github.com/aeolun/react-diff-viewer-continued |
| react-dom | React DOM 呈現 | MIT | https://github.com/facebook/react |
| react-markdown | 將 Markdown 呈現為 React 元件 | MIT | https://github.com/remarkjs/react-markdown |
| recharts | 圖表程式庫 | MIT | https://github.com/recharts/recharts |
| remark-gfm | remark 的 GitHub Flavored Markdown 支援 | MIT | https://github.com/remarkjs/remark-gfm |
| requests | HTTP 程式庫 | Apache-2.0 | https://pypi.org/project/requests/ |
| sql-formatter | SQL 查詢格式化工具 | MIT | https://github.com/sql-formatter-org/sql-formatter |
| sqlglot | SQL 剖析器、轉譯器與最佳化工具 | MIT | https://pypi.org/project/sqlglot/ |
| sqlmodel | 使用 PostgreSQL 與 Pydantic 的 SQL 資料庫工具 | MIT | https://pypi.org/project/sqlmodel/ |
| tailwind-merge | 無衝突地合併 Tailwind CSS 類別 | MIT | https://github.com/dcastil/tailwind-merge |
| uvicorn | ASGI Web 伺服器 | BSD-3-Clause | https://pypi.org/project/uvicorn/ |
