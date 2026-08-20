# 部署指南

Genie Workbench 以 Databricks App 部署。本指南涵蓋兩種支援的安裝路徑：

- Local terminal installer: `scripts/install.sh` plus `scripts/deploy.sh`
- Databricks notebook installer: `notebooks/install.py` from a Databricks Git folder

兩種路徑會部署相同的應用程式並佈建相同的核心資源。 The local path uses the Databricks CLI and Asset Bundles. The notebook path uses notebook-native `WorkspaceClient()` authentication and deploys from a generated workspace source folder.

## 先決條件

### 工作區資源

- 具備下列項目的 Databricks 工作區：
  - 已啟用 Apps
  - SQL Warehouse（建議 Serverless）
  - A Unity Catalog where the GSO schema can be created
  - Lakebase Autoscaling available (選用，但建議 for persistent scan history, starred spaces, and agent sessions)
  - MLflow Prompt Registry enabled (必要 Auto-Optimize judge prompts)
  - Databricks Foundation Model APIs enabled for the curated Create Agent and Auto-Optimize model list

### 安裝程式權限

The installer creates apps, UC objects, Lakebase projects, MLflow experiments, and jobs, and grants the app SP across all of them. **The person running the installer typically needs workspace-admin equivalents.** Non-admins can install only if they hold every entitlement listed in [Authentication & Permissions — Installer Permissions](03-authentication-and-permissions.md#installer-permissions), which also maps each install step to the specific permission it needs.

If you are uncertain, the safest path is to have a workspace admin run the installer (or pair with you while you run it).

### Local terminal installer

Additional local tooling:

- [Databricks CLI](https://docs.databricks.com/dev-tools/cli/install.html) **v0.297.2+** (validated by preflight)
- [uv](https://docs.astral.sh/uv/) - Python package manager
- Node.js ^20.19.0 or >=22.12.0 and npm
- Python 3.11+
- Network access to your configured npm registry. Databricks internal users can use `npm config set registry https://npm-proxy.dev.databricks.com/`; external users should use `npm config set registry https://registry.npmjs.org/`.

### Databricks notebook installer

Additional requirements:

- Repo cloned into a Databricks Git folder
- A Databricks compute session that can run `%pip install`
- No local Databricks CLI profile, Node, npm, or uv setup required

## 初次設定

選擇一條安裝路徑。 Do not mix the local terminal installer and notebook installer for the same app instance unless you intentionally understand which source path is being deployed.

## Option A: Local Terminal Installer

### 1. 複製儲存庫

```bash
git clone <repo-url>
cd databricks-genie-workbench
```

### 2. 使用 Databricks CLI 驗證

```bash
databricks auth login --profile <workspace-profile>
```

> **Do NOT run `databricks bundle init`** — it overwrites the project configuration.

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
7. Create a fresh Lakebase Autoscaling project, choose a different new name, skip persistence, or use advanced existing-project attachment
8. Write `.env.deploy` with your configuration, including the default LLM endpoint
9. 執行 `scripts/deploy.sh` 建置並部署應用程式
10. 解析應用程式的 service principal
11. Optionally grant the SP access to your existing Genie Spaces

## Option B: Databricks Notebook Installer

Use this path when you are already working inside Databricks and do not want a local terminal, Databricks CLI profile, local Node/npm, or local uv setup.

1. 複製儲存庫 into a Databricks Git folder.
2. Open `notebooks/install.py`.
3. Set the notebook widgets:

| Widget | 必要 | 說明 |
|--------|----------|-------------|
| `app_name` | 是 | 要建立或更新的 Databricks App 名稱 |
| `catalog` | Yes | Unity Catalog for GSO tables and artifacts |
| `warehouse_id` | Yes | SQL Warehouse ID used by the app and GSO |
| `lakebase_mode` | 是 | `create`、`existing` 或 `skip` |
| `lakebase_project_name` | Conditional | Lakebase project name for `create` or `existing`; defaults to `<app-name>-lakebase` for `create` |

The notebook user must hold the same permissions listed in [Authentication & Permissions — Installer Permissions](03-authentication-and-permissions.md#installer-permissions). The notebook installer automatically grants visible Genie Spaces to the app service principal, so the notebook user needs `CAN_MANAGE` on each visible space they want the app to manage.

4. Run the notebook from the top.

The notebook:

1. Uses notebook-native Databricks auth via `WorkspaceClient()`
2. Creates or updates the Databricks App
3. Resolves the app service principal
4. Generates a clean source folder under `/Workspace/Users/<you>/.genie-workbench-deploy/<app-name>/app`
5. Excludes deploy-only files, docs, tests, notebooks, `scripts/`, `.git`, `.databricks`, `.env*`, `node_modules`, and `requirements.txt`
6. Provisions the UC schema, volume, GSO tables, CDF, and permissions
7. Provisions or attaches Lakebase when requested
8. Creates or updates the `gso-optimization-job` job with the SDK/Jobs API
9. Renders a patched `app.yaml` into the generated source folder
10. Patches app OAuth scopes and resources
11. Deploys the app from the generated source folder
12. Grants the app SP access to visible Genie Spaces

The Git folder remains unchanged. The generated workspace folder is deployment output; do not edit it by hand. To update a notebook-installed app, pull the latest repo changes in Databricks Git and re-run `notebooks/install.py` from the top.

## Lakebase (optional project)

Lakebase 提供持久儲存 for scan history, starred spaces, and agent sessions. Without it, the app uses in-memory storage (data lost on restart).

The guided installer recommends creating a fresh Lakebase Autoscaling project
for each new app instance. It defaults to `<app-name>-lakebase` and, if that
name already exists, suggests a numbered fresh name instead. If you choose to
skip Lakebase, the app still deploys but history and starred spaces are stored
only in memory.

**For a new or deliberately attached Lakebase project, setup is fully automated by the installer:**
- Creates the Lakebase Autoscaling project via the SDK (`scripts/setup_lakebase.py`) if it does not exist
- 為應用程式 service principal 建立 Postgres role
- 授予資料庫權限（CONNECT、CREATE ON DATABASE）
- 透過 Apps API 將 `postgres` 資源連結至應用程式

The local terminal path runs this through `deploy.sh`. The notebook path runs the same resource flow through `scripts.deploy_lib.lakebase`. The app creates the `genie` schema and tables on first startup. Since the SP executes the DDL, it owns all objects - no manual grants needed.

The local terminal installer writes the project name as `GENIE_LAKEBASE_INSTANCE` in
`.env.deploy`. The notebook installer reads the Lakebase project from widgets.
If you skip Lakebase during install, set `GENIE_LAKEBASE_INSTANCE` later and
run `./scripts/deploy.sh --update` for the local path, or set the notebook
`lakebase_mode`/`lakebase_project_name` widgets and rerun `notebooks/install.py`.
Attaching an existing Lakebase project is an advanced path that requires
explicit confirmation because cross-app reuse can fail on object ownership.

> **Note:** The GRANT step requires `psycopg[binary]` in the project venv (installed by `uv sync`). If unavailable, the script prints the commands to run manually in the Lakebase SQL Editor.

### Lakebase reuse and app identity

Lakebase app state is tied to the Databricks App service principal that first
created the `genie` schema. For normal updates, keep `GENIE_APP_NAME`
unchanged and update through the same install path:

```bash
./scripts/deploy.sh --update
```

For notebook-installed apps, rerun `notebooks/install.py` with the same
`app_name` and Lakebase widget values.

Do not point a new app instance at a Lakebase project that already contains a
`genie` schema from an older app instance. A new Databricks App gets a new
service principal, so existing tables and sequences can remain owned by the
old app principal. In that state, IQ scans can fail with:

```text
permission denied for sequence scan_results_id_seq
```

If you need a new app instance, use a fresh Lakebase project name. Cross-app
Lakebase reuse is not a supported install path unless a Lakebase project owner
or workspace admin deliberately migrates ownership of the existing `genie`
schema, tables, and sequences.

## `deploy.sh` 的工作內容

### 完整部署（8 個步驟）

1. **Pre-flight 檢查** — 驗證工具、CLI profile、warehouse、catalog 與應用程式狀態
2. **建置前端** — `npm ci` + `npm run build`（嚴格 lockfile）
3. **建立應用程式** — `databricks apps create`（應用程式已存在時略過）
4. **同步檔案** — `databricks sync --full` + 明確上傳 `frontend/dist/`
5. **授予 UC 權限** — 解析應用程式 SP、建立 GSO schema／資料表、授予 SP 存取權並啟用 CDF
6. **設定最佳化工作** — 建置 GSO wheel、上傳 notebook、建立／尋找 Databricks 工作、授予 SP CAN_MANAGE
7. **重新部署應用程式** — 以設定值修補 `app.yaml`、設定 scope 並部署
8. **驗證** — 檢查重要檔案，等待部署成功

## What `notebooks/install.py` Does

The notebook installer uses the shared `scripts.deploy_lib` Python library. It keeps `app.yaml` in the Git folder as a template and writes only the patched copy into the generated workspace source folder.

Key differences from `deploy.sh`:

- Auth uses notebook-native `WorkspaceClient()`, not a local CLI profile.
- App source is generated under `/Workspace/Users/<you>/.genie-workbench-deploy/<app-name>/app`.
- `requirements.txt` is intentionally excluded so Databricks Apps uses `uv sync` from `pyproject.toml` and `uv.lock`.
- The GSO job is created or reset through the SDK/Jobs API instead of `databricks bundle deploy`.
- The checked-in `app.yaml`, `databricks.yml`, `scripts/install.sh`, and `scripts/deploy.sh` are not mutated.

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
- The Databricks App
- 執行階段建立的工作
- Bundle 管理的最佳化工作

它**不會**移除：
- Lakebase 資料（`databricks_postgres` 中的 `genie` schema）
- Unity Catalog schema／資料表（`<catalog>.genie_space_optimizer` 及其資料表）
- Genie Space SP permissions granted during install
- 安裝期間建立的 MLflow 實驗
- 同步資料表（若為手動建立）

若要完整拆除，請手動清理這些項目。

## 設定參考

For the local terminal installer, set these in `.env.deploy` or as environment variables. For the notebook installer, the equivalent values come from notebook widgets.

| 變數 | 必要 | 預設值 | 說明 |
|----------|----------|---------|-------------|
| `GENIE_WAREHOUSE_ID` | 是 | — | SQL Warehouse ID |
| `GENIE_CATALOG` | 是 | — | Unity Catalog 名稱（需要 CREATE SCHEMA） |
| `GENIE_APP_NAME` | 否 | `genie-workbench` | Databricks App 名稱（工作區中唯一） |
| `GENIE_DEPLOY_PROFILE` | 否 | `DEFAULT` | Databricks CLI profile 名稱 |
| `GENIE_LLM_MODEL` | No | `databricks-claude-sonnet-4-6` | Default LLM serving endpoint; users can override per Create Agent session or Auto-Optimize run when the model is in the curated compatibility list |
| `GENIE_LAKEBASE_INSTANCE` | No | empty | Lakebase Autoscaling project to use or create; installer defaults new installs to `<app-name>-lakebase`; keep stable for the same app, use a fresh project for a new app instance |

## Manual Setup (without local terminal installer)

若偏好非互動式本機終端設定：

### 1. 建立 `.env.deploy`

```bash
cat > .env.deploy <<'EOF'
GENIE_WAREHOUSE_ID=<your-sql-warehouse-id>
GENIE_CATALOG=<your-catalog-name>
GENIE_APP_NAME=genie-workbench
GENIE_DEPLOY_PROFILE=genie-workbench
GENIE_LLM_MODEL=databricks-claude-sonnet-4-6
GENIE_LAKEBASE_INSTANCE=genie-workbench-lakebase
EOF
```

### 2. 部署

```bash
./scripts/deploy.sh
```

## 平台建置策略

Databricks Apps 平台會偵測根目錄的 `package.json`，執行 `npm install`，再執行 `npm run build`。為避免跨平台失敗與重複建置：

- **Root `postinstall`**: No-op. It does not invoke nested npm commands during `npm install`.
- **Root `build`**: Checks for pre-built `frontend/dist/index.html`. If present (uploaded by `deploy.sh`), skips the rebuild. If dist is missing, runs `cd frontend && npm ci && npm run build`.
- **Python 相依套件**：在平台上使用 `uv sync`（因為 `requirements.txt` 透過 `.databricksignore` 排除）。這會建立含 SHA256 驗證雜湊的乾淨 venv。

## 相依套件安全性

所有相依套件都鎖定在含完整性雜湊的精確版本。Lockfile 是唯一真實來源。

| 檔案 | 涵蓋範圍 | 驗證 |
|------|--------|-------------|
| `uv.lock` | Root Python transitive deps | SHA256 hashes |
| `packages/genie-space-optimizer/uv.lock` | GSO Python deps | SHA256 hashes |
| `frontend/package-lock.json` | Frontend npm deps | SHA-512 integrity |
| `packages/genie-space-optimizer/package-lock.json` | GSO UI npm deps | SHA-512 integrity |

### 更新 Python 相依套件

```bash
uv lock --upgrade-package <package-name>
uv export --frozen --no-dev --no-hashes --format requirements-txt > requirements.txt
git add uv.lock requirements.txt
```

> 不要手動編輯 `requirements.txt`。它由 `uv.lock` 產生。

### 更新 npm 相依套件

```bash
cd frontend
npm install <package>@<new-version>
# Update package.json to exact version (remove ^ prefix)
git add package.json package-lock.json
```

Committed npm lockfiles must stay registry-neutral. Keep `omit-lockfile-registry-resolved=true` in project `.npmrc` files so future updates do not commit private registry hosts. Public `registry.npmjs.org` lockfile URLs are safe because npm can rewrite them to the configured registry; configure private/public npm registry hosts in user or global npm config only.

## 一般工作流程

```bash
# Local terminal path, first time
./scripts/install.sh

# Local terminal path, after code changes
./scripts/deploy.sh --update

# Local terminal path, tear down
./scripts/deploy.sh --destroy
```

For the Databricks notebook path, pull the latest repo changes in the Databricks Git folder and rerun `notebooks/install.py` from the top.

## 相關文件

- [Operations Guide](09-operations-guide.md) — post-deploy monitoring and management
- [Authentication & Permissions](03-authentication-and-permissions.md) — SP permissions granted during deploy
- [Troubleshooting](appendices/B-troubleshooting.md) — 常見部署問題
- [Environment Variables](appendices/C-environment-variables.md) — 完整變數參考
