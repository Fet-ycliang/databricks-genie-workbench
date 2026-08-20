---
sidebar_position: 3
description: "初次設定、部署命令、Lakebase 與設定參考。"
---

# 部署指南

Genie Workbench 以 Databricks App 部署。本指南涵蓋兩種支援的安裝路徑：

- **方法 1（建議）：Databricks Workspace Notebook** — 直接在 Databricks 工作區 UI 內執行 `notebooks/install.py`，使用 notebook 原生的 `WorkspaceClient()` 驗證。不需要設定本機終端、CLI profile、Node、npm 或 uv。
- **方法 2（備用）：本機終端** — 使用 Databricks CLI 與 Asset Bundles 執行 `scripts/install.sh` 及 `scripts/deploy.sh`。

兩種路徑會部署相同的應用程式並佈建相同的核心資源。如果你已在 Databricks 內工作，請使用方法 1。

## 先決條件

### 工作區資源

具備下列項目的 Databricks 工作區：

- 已啟用 Apps
- SQL Warehouse（建議 Serverless）
- 具備 CREATE SCHEMA 權限的 Unity Catalog
- 可用的 Lakebase Autoscaling（選用，但建議用於持久化掃描歷史、加星號 Agent 與 Agent Session）
- 已啟用 MLflow Prompt Registry（Auto-Optimize 評判器 prompt 必要）
- 已啟用 Databricks Foundation Model API（精選 Create Agent 與 Auto-Optimize 模型清單必要）

### 啟用必要的預覽功能

安裝前，請在 Databricks **Previews** 頁面啟用下列項目（工作區管理員管理預覽切換）：

- **Managed MLflow Prompt Registry**（Beta）— Auto-Optimize 評判器 prompt 必要
- **Databricks Apps – On-Behalf-Of User Authorization**（Public Preview）

:::note
On-Behalf-Of User Authorization 讓應用程式能以已登入使用者身分操作（OBO 驗證）。沒有它，需要使用者身分的 Genie API 呼叫會失敗。詳細資料請參閱[驗證與權限](/docs/platform/authentication)。
:::

### 安裝程式權限

安裝程式會建立應用程式、UC 物件、Lakebase 專案、MLflow 實驗與工作，並在所有這些資源上授予應用程式 service principal 權限。**執行安裝程式的人通常需要相當於 workspace-admin 的權限。**若不確定，請讓工作區管理員執行安裝程式。完整資格清單請參閱[驗證與權限](/docs/platform/authentication)。

### 方法 1（notebook）先決條件

- The repo cloned into a Databricks Git folder (covered in the steps below)
- A Serverless compute session (**environment v5**) that can run the notebook

### 方法 2（本機終端）先決條件

- [Databricks CLI](https://docs.databricks.com/dev-tools/cli/install.html) **v0.297.2+** (validated by preflight)
- [uv](https://docs.astral.sh/uv/) — Python package manager
- Node.js ^20.19.0 or >=22.12.0 and npm
- Python 3.11+
- **Network access to your npm registry** — required to install frontend npm dependencies during the build step. Databricks internal users can run `npm config set registry https://npm-proxy.dev.databricks.com/`; external users use `registry.npmjs.org`. If you are behind a corporate firewall or VPN that blocks this, allowlist the registry or connect via a network that permits outbound HTTPS to it. The deploy script validates this connectivity during pre-flight checks.

## 初次設定

選擇一條安裝路徑。除非你明確了解正在部署哪個來源路徑，否則不要對同一應用程式執行個體混用方法 1 與方法 2。

## 方法 1：Databricks Workspace Notebook（建議）

若你已在 Databricks 內工作，請使用此路徑。它完全在工作區 UI 中執行——不需要本機終端、CLI profile、Node、npm 或 uv。

### 1. 將儲存庫複製到工作區

在 Databricks 工作區前往 **Workspace → Create → Git folder**，並貼上儲存庫 URL：

```
https://github.com/databricks-solutions/databricks-genie-workbench.git
```

這會建立包含完整專案（包括 `notebooks/install.py`）的 Git 資料夾。

### 2. 執行 `notebooks/install.py`

開啟 `notebooks/install.py`，連結 **Serverless** compute session（**environment v5**），設定 notebook widget，然後按一下 **Run All**。

| Widget | 必要 | 說明 |
|--------|----------|-------------|
| `app_name` | 是 | 要建立或更新的 Databricks App 名稱 |
| `catalog` | 是 | 最佳化器寫入資料表與成品的 Unity Catalog |
| `warehouse_id` | 是 | 應用程式與 GSO 使用的 Serverless SQL Warehouse ID |
| `lakebase_mode` | 是 | `create`、`existing` 或 `skip` |
| `lakebase_project_name` | 條件式 | `create` 或 `existing` 的 Lakebase 專案名稱；`create` 預設為 `<app-name>-lakebase`。`lakebase_mode` 為 `skip` 時留白 |

:::note
Notebook 使用者必須具備[安裝程式權限](/docs/platform/authentication)。Notebook 會自動將可見 Genie Agent 的權限授予應用程式 service principal，因此使用者對想讓應用程式管理的每個可見 Agent 都需要 `CAN_MANAGE`。
:::

<!-- TODO(screenshot): the installer notebook open in the workspace with widgets visible -->
<!-- TODO(screenshot): example of the input variables filled in -->

### 3. Notebook 的工作內容

安裝程式使用共用的 `scripts.deploy_lib` Python library 與 notebook 原生 `WorkspaceClient()` 驗證。它會：

1. 建立或更新 Databricks App，並解析其 service principal
2. 在 `/Workspace/Users/<you>/.genie-workbench-deploy/<app-name>/app` 下產生乾淨的來源資料夾（排除僅部署檔案、docs、tests、notebooks、`scripts/`、`.git`、`.env*`、`node_modules` 與 `requirements.txt`）
3. 佈建 UC schema、volume、GSO 資料表、CDF 與權限
4. 需要時佈建或連結 Lakebase
5. 透過 SDK／Jobs API 建立或更新 GSO 最佳化工作（`<app-name>-gso-optimization-job`）
6. 將修補後的 `app.yaml` 寫入產生的來源資料夾，並修補應用程式 OAuth scope 與資源
7. 從產生的來源資料夾部署應用程式
8. 授予應用程式 SP 存取可見 Genie Agent 的權限

Git 資料夾絕不會修改——產生的工作區資料夾是部署輸出；不要手動編輯。

### 4. 更新由 notebook 安裝的應用程式

在 Databricks Git 資料夾拉取最新儲存庫變更，然後使用相同的 `app_name` 與 Lakebase widget 值，從頭重新執行 `notebooks/install.py`。

## 方法 2：本機終端安裝程式（備用）

若偏好使用 Databricks CLI 從本機電腦部署，請使用此路徑。

### 1. 複製儲存庫

```bash
git clone https://github.com/databricks-solutions/databricks-genie-workbench.git
cd databricks-genie-workbench
```

### 2. 使用 Databricks CLI 驗證

```bash
databricks auth login --profile <workspace-profile>
```

:::danger
**不要執行 `databricks bundle init`**——它會覆寫專案設定。
:::

### 3. 執行引導式安裝程式

```bash
./scripts/install.sh
```

安裝程式會：

1. 檢查先決條件（CLI 版本、Node、Python、npm、uv）
2. 詢問 Databricks CLI profile
3. 詢問 catalog（從工作區自動探索）
4. 詢問 SQL warehouse（自動探索）
5. 選擇性設定 MLflow 追蹤（建立或連結實驗）
6. 詢問應用程式名稱
7. 詢問 Lakebase Autoscaling 專案（create／existing／skip）
8. 以你的設定寫入 `.env.deploy`（包括預設 LLM 端點）
9. 執行 `scripts/deploy.sh` 建置並部署應用程式
10. 解析應用程式的 service principal
11. 選擇性授予 SP 存取現有 Genie Agent 的權限

## Lakebase（自動化）

Lakebase 為掃描歷史、加星號 Agent 與 Agent Session 提供持久儲存。沒有 Lakebase 時，應用程式使用記憶體內儲存（重新啟動後資料遺失）。

**兩種安裝路徑都會完全自動化 Lakebase 設定：**
- 透過 SDK 建立 Lakebase Autoscaling 專案
- 為應用程式 service principal 建立 Postgres role
- 授予資料庫權限（CONNECT、CREATE ON DATABASE）
- 透過 Apps API 將 `postgres` 資源連結至應用程式

應用程式第一次啟動時會建立 `genie` schema 與資料表。由於 SP 執行 DDL，因此擁有所有物件——不需要手動授予權限。

Notebook 路徑從 `lakebase_mode`／`lakebase_project_name` widget 讀取 Lakebase 專案。本機終端路徑會詢問專案名稱（預設為應用程式名稱，並以 `GENIE_LAKEBASE_INSTANCE` 儲存在 `.env.deploy`）。兩者都不需要手動步驟。

:::note
GRANT 步驟需要專案 venv 中的 `psycopg[binary]`（由 `uv sync` 安裝）。若不可用，指令碼會列出可在 Lakebase SQL Editor 手動執行的命令。
:::

## `deploy.sh` 的工作內容

這適用於**方法 2（本機終端）**。Notebook 安裝程式則透過 `scripts.deploy_lib` library 執行等效步驟——請參閱[Notebook 的工作內容](#3-what-the-notebook-does)。

### 完整部署（8 個步驟）

1. **Pre-flight 檢查** — 驗證工具、CLI profile、warehouse、catalog 與應用程式狀態
2. **建置前端** — `npm ci` + `npm run build`（嚴格 lockfile）
3. **建立應用程式** — `databricks apps create`（應用程式已存在時略過）
4. **同步檔案** — `databricks sync --full` + 明確上傳 `frontend/dist/`
5. **授予 UC 權限** — 解析應用程式 SP、建立 GSO schema／資料表、授予 SP 存取權並啟用 CDF
6. **設定最佳化工作** — 建置 GSO wheel、上傳 notebook、建立／尋找 Databricks 工作、授予 SP CAN_MANAGE
7. **重新部署應用程式** — 以設定值修補 `app.yaml`、設定 scope 並部署
8. **驗證** — 檢查重要檔案，等待部署成功

### 部署命令

```bash
./scripts/deploy.sh                           # Full deploy
./scripts/deploy.sh --update                  # Code-only update (skips app creation)
./scripts/deploy.sh --destroy                 # Tear down app and clean up jobs
./scripts/deploy.sh --destroy --auto-approve  # Tear down without confirmation
```

### `--update` 會略過的內容

`--update` 會略過步驟 3（應用程式建立）。初次部署後反覆進行程式碼變更時使用它。

### `--destroy` 會清理的內容（以及不會清理的內容）

`--destroy` 會刪除：
- Databricks App
- 執行階段建立的工作
- Bundle 管理的最佳化工作

它**不會**移除：
- Lakebase 資料（`databricks_postgres` 中的 `genie` schema）
- Unity Catalog schema／資料表（`<catalog>.genie_space_optimizer` 及其資料表）
- 安裝期間授予的 Genie Agent SP 權限
- 安裝期間建立的 MLflow 實驗
- 同步資料表（若為手動建立）

若要完整拆除，請手動清理這些項目。

## 設定參考

在 `.env.deploy` 或環境變數中設定下列項目：

| 變數 | 必要 | 預設值 | 說明 |
|----------|----------|---------|-------------|
| `GENIE_WAREHOUSE_ID` | 是 | — | SQL Warehouse ID |
| `GENIE_CATALOG` | 是 | — | Unity Catalog 名稱（需要 CREATE SCHEMA） |
| `GENIE_APP_NAME` | 否 | `genie-workbench` | Databricks App 名稱（工作區中唯一） |
| `GENIE_DEPLOY_PROFILE` | 否 | `DEFAULT` | Databricks CLI profile 名稱 |
| `GENIE_LLM_MODEL` | 否 | `databricks-claude-sonnet-4-6` | LLM serving 端點 |
| `GENIE_LAKEBASE_INSTANCE` | 否 | 空白 | Lakebase Autoscaling 專案名稱（由部署自動佈建）；安裝程式建議 `<app-name>-lakebase` |

## 手動設定（方法 2，不使用安裝程式）

若偏好非互動式本機終端設定：

### 1. 建立 `.env.deploy`

```bash
cat > .env.deploy <<'EOF'
GENIE_WAREHOUSE_ID=<your-sql-warehouse-id>
GENIE_CATALOG=<your-catalog-name>
GENIE_APP_NAME=genie-workbench
GENIE_DEPLOY_PROFILE=genie-workbench
GENIE_LLM_MODEL=databricks-claude-sonnet-4-6
GENIE_LAKEBASE_INSTANCE=genie-workbench
EOF
```

### 2. 部署

```bash
./scripts/deploy.sh
```

## 平台建置策略

Databricks Apps 平台會偵測根目錄的 `package.json`，執行 `npm install`，再執行 `npm run build`。為避免跨平台失敗與重複建置：

- **根目錄 `postinstall`**：不執行任何操作。前端相依套件由本機 `deploy.sh` 安裝。
- **根目錄 `build`**：檢查預先建置的 `frontend/dist/index.html`。若存在（由 `deploy.sh` 上傳），則略過重新建置；只有 dist 缺少時才 fallback 至完整建置。
- **Python 相依套件**：在平台上使用 `uv sync`（因為 `requirements.txt` 透過 `.databricksignore` 排除）。這會建立含 SHA256 驗證雜湊的乾淨 venv。

## 相依套件安全性

所有相依套件都鎖定在含完整性雜湊的精確版本。Lockfile 是唯一真實來源。

| 檔案 | 涵蓋範圍 | 驗證 |
|------|--------|-------------|
| `uv.lock` | Workspace-wide Python transitive deps (root + GSO) | SHA256 hashes |
| `frontend/package-lock.json` | Frontend npm deps | SHA-512 integrity |
| `packages/genie-space-optimizer/package-lock.json` | GSO UI npm deps | SHA-512 integrity |

### 更新 Python 相依套件

```bash
uv lock --upgrade-package <package-name>
uv export --frozen --no-dev --no-hashes --format requirements-txt \
  | grep -v "^-e " > requirements.txt
echo "-e ./packages/genie-space-optimizer" >> requirements.txt
git add uv.lock requirements.txt
```

:::warning
不要手動編輯 `requirements.txt`。它由 `uv.lock` 產生。
:::

### 更新 npm 相依套件

```bash
cd frontend
npm install <package>@<new-version>
# Update package.json to exact version (remove ^ prefix)
git add package.json package-lock.json
```

## 一般工作流程

**方法 1（notebook）：**在 Databricks Git 資料夾拉取最新儲存庫變更，並從頭重新執行 `notebooks/install.py`——初次安裝與更新皆如此。

**方法 2（本機終端）：**

```bash
# First time
./scripts/install.sh

# After code changes
./scripts/deploy.sh --update

# Tear down
./scripts/deploy.sh --destroy
```

## 相關文件

- [操作指南](/docs/platform/operations) — 部署後監控與管理
- [驗證與權限](/docs/platform/authentication) — 部署期間授予的 SP 權限
- [疑難排解](/docs/reference/troubleshooting) — 常見部署問題
- [環境變數](/docs/reference/environment-variables) — 完整變數參考
