# Genie Workbench

用於建立、評分及最佳化 Genie Spaces 的 Databricks App。FastAPI 後端與 React/Vite 前端一同部署在 Databricks Apps 上。它僅在 Databricks Apps 平台執行——沒有本機開發伺服器。

## 重要規則

- **請勿在本機執行 `uvicorn`。** App 需要 Databricks OBO 驗證、Lakebase PostgreSQL 及僅在 Databricks App 內可用的模型服務端點。
- **請勿執行 `databricks bundle init`。** 它會覆寫專案的 `databricks.yml` 並破壞現有設定。
- **請勿在建置或部署指令碼中使用 `npm install`**——一律使用 `npm ci`。`npm install` 可能在 `^` 範圍內無提示地升級套件；`npm ci` 會強制使用確切的鎖定檔。
- **請勿手動編輯 `requirements.txt`。** 它由 `uv.lock` 產生，作為與 pip 相容的參考，但會透過 `.databricksignore` 從部署中排除。平台使用 `uv sync`（pyproject.toml + uv.lock）進行經雜湊驗證的安裝。
- **後端邏輯在 `backend/tests/` 中有離線單元測試**（`./scripts/test.sh`）——請在本機執行。但整合／E2E 測試（驗證、Lakebase、服務端點）必須部署到實際 Databricks 工作區後進行，而不是在本機執行伺服器。

## Commands

```bash
# Python (local tooling only — not required for deploy)
uv sync --frozen                         # Install from uv.lock (strict)
uv pip install -e .                      # Fallback: install without lock enforcement

# Frontend (from frontend/)
cd frontend && npm ci && npm run build   # Build for production (strict lockfile)
cd frontend && npm run lint              # ESLint

# Deploy
./scripts/install.sh                     # First-time setup (interactive, creates .env.deploy)
./scripts/deploy.sh                      # Full deploy: build + sync + configure + redeploy
./scripts/deploy.sh --update             # Code-only update (faster, skips app creation)
./scripts/deploy.sh --destroy            # Tear down app and clean up jobs (see Gotchas for scope)
./scripts/deploy.sh --destroy --auto-approve  # Tear down without confirmation prompt
# Databricks notebook install path: clone into Databricks Git and run notebooks/install.py

# Dependency management
# requirements.txt is auto-generated from uv.lock — do not edit manually.
# After adding/bumping a Python dep in pyproject.toml:
uv lock --upgrade-package <package-name>
uv export --frozen --no-dev --no-hashes --format requirements-txt > requirements.txt

# Backend unit tests (offline, no running server — pytest in backend/tests/)
./scripts/test.sh                 # Run full backend suite (installs dev deps if missing)
./scripts/test.sh -v              # Verbose
./scripts/test.sh -k scanner      # Run a single test file/selection (e.g. test_scanner.py)
# Configured in pyproject.toml: testpaths=backend/tests, asyncio_mode=auto

# Integration/E2E tests (require running backend at localhost:8000)
python tests/test_e2e_local.py    # E2E create agent tests
python tests/test_full_schema.py  # Schema validation
# Deployed E2E tests require: pip install playwright && playwright install chromium
python tests/test_e2e_deployed.py
```

## 架構

```
backend/
  main.py                  # FastAPI app entry point, OBO middleware, static file serving
  models.py                # All Pydantic models (shared between routers/services)
  prompts.py               # Prompt templates for analysis/fix agent
  genie_creator.py         # Genie Space creation logic (API calls, config assembly)
  sql_executor.py          # SQL execution via Databricks SQL warehouse
  _telemetry.py            # Databricks SDK telemetry constants (PRODUCT_VERSION — keep in sync with pyproject.toml)
  routers/
    analysis.py            # /api/space/* (fetch, parse), /api/settings, /api/models, /api/debug/auth
    spaces.py              # /api/spaces/* (list, scan, history, star, fix)
    admin.py               # /api/admin/* (dashboard, leaderboard, alerts)
    auth.py                # /api/auth/me
    create.py              # /api/create/* (agent chat, UC discovery, wizard)
    auto_optimize.py       # /api/auto-optimize/* (GSO engine proxy)
    _validators.py         # Shared FastAPI path-param validators (e.g. RunId — uuid4-enforced)
  services/
    auth.py                # OBO auth (ContextVar), SP fallback, WorkspaceClient mgmt
    prompt_registry.py     # Thin re-export of genie_space_optimizer.common.prompt_registry (shared probe — see Key Patterns)
    genie_client.py        # Databricks Genie API (fetch space, list spaces, query for SQL)
    scanner.py             # Rule-based IQ scoring engine (0-12, 12 checks, 3-tier maturity, UC-enriched)
    fix_agent.py           # LLM agent (Quick Fix in UI) that generates JSON patches and applies via Genie API
    create_agent.py        # Multi-turn LLM agent for creating new Genie Spaces
    create_agent_session.py # Session persistence for create agent (Lakebase)
    create_agent_tools.py  # Tool definitions for create agent (UC discovery, SQL, etc.)
    plan_builder.py        # Parallel plan generation — builds Genie Space plans via concurrent LLM calls
    gso_lakebase.py        # GSO synced table reads from Lakebase PostgreSQL
    lakebase.py            # PostgreSQL persistence (asyncpg pool, in-memory fallback)
    llm_utils.py           # OpenAI-compatible LLM client via Databricks serving endpoints
    model_catalog.py       # Curated list + validation of user-selectable chat serving endpoints (/api/models)
    uc_client.py           # Unity Catalog browsing (catalogs, schemas, tables)
  watch/                   # GenieWatch observability surface (see Key Patterns) — all routes under /api/watch/*
    routers/               # spaces, cost, usage, feedback, resources, settings, admin
    services/              # system_tables (SP-only reads), conversations_client, genie_client, uc_client
    models.py              # GenieWatch Pydantic models
  prompts/                 # Prompt templates for analysis
  prompts_create/          # Prompt templates for create agent (multi-file, modular)
  references/schema.md     # Genie Space JSON schema reference
  tests/                   # Offline pytest unit suite (scanner, fix/create agent, llm_utils, sql validation) — run via ./scripts/test.sh
scripts/
  install.sh               # Guided first-time setup (creates .env.deploy, provisions resources)
  deploy.sh                # Build + bundle deploy (job) + app deploy (idempotent)
  deploy_lib/              # Shared Python deployment library used by notebooks/install.py
  preflight.sh             # Pre-deploy validation checks
  build.sh                 # Frontend build
  test.sh                  # Run the backend pytest suite (installs dev deps if missing)
  deploy-config.sh         # Shared deploy configuration/variables
  grant_permissions.py     # Grants required permissions for app resources
  setup_lakebase.py        # Automates Lakebase Autoscaling project, SP role, and grants
  setup_synced_tables.py   # Sets up GSO synced tables in Lakebase
notebooks/
  install.py               # Databricks-native installer using WorkspaceClient() and generated workspace source
frontend/
  src/
    App.tsx                # Root: five views — SpaceList | SpaceDetail | AdminDashboard | CreateSpace | HowItWorks
    lib/api.ts             # All API calls (fetch, SSE streaming helpers)
    types/index.ts         # TypeScript types mirroring backend Pydantic models
    components/            # UI components (analysis, optimization, fix agent, etc.)
      auto-optimize/       # GSO pipeline UI (24 components: config, run history, patches, scores, etc.)
    pages/                 # SpaceList, SpaceDetail, AdminDashboard, HowItWorks, HistoryTab, IQScoreTab
    watch/                 # GenieWatch UI (own api.ts/types), lazy-loaded as AdminDashboard sub-tabs
    hooks/                 # useAnalysis, useTheme
  vite.config.ts           # Vite config with /api proxy to localhost:8000
packages/
  genie-space-optimizer/   # GSO engine: separate Python package deployed as a wheel
                           # Has its own pyproject.toml, uv.lock, package.json, package-lock.json
```

## 關鍵模式

### 驗證 (OBO)
在 Databricks Apps 上，使用者身分透過 `x-forwarded-access-token` 標頭傳遞。`main.py` 中的 `OBOAuthMiddleware` 將權杖儲存在 `ContextVar`。所有服務都會呼叫 `get_workspace_client()`；若已設定則傳回 OBO 用戶端，否則傳回 SP singleton。某些 Genie API 呼叫需要 SP 驗證（缺少 `genie` OAuth scope）——請參閱 `genie_client.py` 中的 `_is_scope_error()` fallback。

### SSE 串流
兩個端點使用含 `text/event-stream` 的 `StreamingResponse`：
- `/api/spaces/{id}/fix` — 修正代理程式修補（10 秒 keepalive）
- `/api/create/agent/chat` — 具有型別事件（session、step、thinking、tool_call、tool_result、message_delta、message、created、updated、heartbeat、error、done）的多輪代理程式，以及 15 秒 keepalive

前端透過 `lib/api.ts` 中手動使用的 `fetch` + `ReadableStream`（不是 EventSource）消費這些資料。以 `\n\n` 分割緩衝區。

### Lakebase 持久性
`services/lakebase.py` 使用 asyncpg；未設定 `LAKEBASE_HOST` 時會妥善 fallback 至記憶體內的 dict。它同時支援已佈建的 Lakebase 與 Lakebase Autoscaling——針對 autoscaling，使用 `client.postgres.get_endpoint()` 解析 DNS，並使用 `client.postgres.generate_database_credential()` 取得 OAuth 權杖。App 啟動時透過 `_ensure_schema()` 建立 schema 與資料表（SP 擁有它所建立的一切）。本機終端機路徑透過 `scripts/setup_lakebase.py`，notebook 路徑則透過 `scripts.deploy_lib.lakebase`，自動化 Lakebase 專案、SP 角色及資料庫層級授權（CONNECT、CREATE）。

### LLM 呼叫
所有 LLM 呼叫都使用與 OpenAI 相容的 API，經由 Databricks 模型服務端點進行。模型透過 `LLM_MODEL` 環境變數設定（預設：`databricks-claude-sonnet-4-6`）。`services/model_catalog.py` 透過 `/api/models` 公開精選的聊天相容端點，讓 UI 可針對每次 Create Agent／Auto-Optimize 執行覆寫模型；`validate_chat_model()` 會保護這些覆寫。MLflow 追蹤為選用功能——由 `MLFLOW_EXPERIMENT_ID` 控制。

### GenieWatch（可觀測性介面）
`backend/watch/` 是掛載於 `/api/watch/*` 下的獨立子系統（在 `main.py` 中個別註冊），在前端以 `AdminDashboard` 內延遲載入的子索引標籤呈現（Spaces / Cost / Resources / Feedback / Settings）。它會查詢 Databricks **system tables**（`system.query.history`、`system.billing.usage`、`system.access.audit`、`system.access.table_lineage`），回報每個空間的成本、使用量、意見回饋及已執行資源的 lineage。System tables **無法由 OBO 讀取**，因此 `watch/services/system_tables.py` 一律以**服務主體**（`get_service_principal_client()`）執行，並將結果快取在處理程序內的 TTL 快取中。SP 需要 `USE CATALOG system` 加上 schema／SELECT 授權——`scripts/grant_permissions.py` 是該授權清單的唯一依據。watch 前端位於 `frontend/src/watch/`，擁有自己的 `api.ts`（基底 `/api/watch`）與型別，並維持命名空間以避免與 Workbench API 介面衝突。

### 分析
IQ Scan（`scanner.py`）是唯一的分析路徑——規則式且即時，以 12 項檢查產生 0-12 分及 3 級成熟度（Not Ready / Ready to Optimize / Trusted）。評分前，`scan_space()` 會以上游 Unity Catalog 資料表／資料行描述豐富設定，因此即使該中繼資料未內嵌於 Genie Space 設定中，檢查 2–3 也能反映 UC 中存在的中繼資料。`routers/analysis.py` 僅處理空間擷取／剖析及設定——不會執行分析。

### 兩條獨立的最佳化路徑
- **Quick Fix**（`fix_agent.py`）：由掃描發現觸發，自動套用 JSON 修補
- **Auto-Optimize**（`auto_optimize.py` + `packages/genie-space-optimizer/` 中的 GSO engine）：完整的基準測試驅動最佳化管線。兩者彼此獨立。

## 環境變數

定義於 `app.yaml`。主要變數：
- `SQL_WAREHOUSE_ID` — 來自 App 資源 `sql-warehouse`
- `LLM_MODEL` — 服務端點名稱
- `LAKEBASE_HOST`、`LAKEBASE_PORT`、`LAKEBASE_DATABASE`、`LAKEBASE_INSTANCE_NAME` — Lakebase 設定
- `MLFLOW_EXPERIMENT_ID` — 啟用 MLflow 追蹤（啟動時驗證，若無效則清除）
- `GENIE_TARGET_DIRECTORY` — 建立新空間的位置（預設 `/Shared/`）
- `DEV_USER_EMAIL` — 僅供本機開發使用
- `GSO_CATALOG`、`GSO_SCHEMA` — 最佳化資料表所在的 Unity Catalog 位置
- `GSO_JOB_ID` — 由部署指令碼根據 bundle 狀態自動注入
- `GSO_WAREHOUSE_ID` — GSO 查詢使用的 SQL warehouse（來自 App 資源）

本機終端機部署設定使用 `.env.deploy`（由 `scripts/install.sh` 根據 `.env.deploy.template` 建立）。Databricks notebook 安裝程式使用 `notebooks/install.py` 中的 widgets，並僅將修補後的 `app.yaml` 寫入產生的工作區來源資料夾。

## 開發／測試流程

沒有本機開發伺服器——所有測試都透過將程式碼同步至 Databricks 並重新部署來完成：

1. 在本機編輯程式碼
2. 本機終端機安裝執行 `./scripts/deploy.sh --update`，或 notebook 安裝重新執行 `notebooks/install.py`
3. 在已部署的 Databricks App 中測試

請勿建議在本機執行 `uvicorn` 或 `npm run dev`。App 依賴 Databricks 管理的資源（OBO 驗證、Lakebase、服務端點），這些資源在 Databricks App 環境外無法使用。

## 相依性安全性政策

此專案將所有直接相依項目鎖定為確切版本，並透過含完整性雜湊的鎖定檔解析
轉移相依項目。

**政策：**

- `pyproject.toml` 與 `package.json` 僅使用確切版本（Python 為 `==1.2.3`，
  npm 為 `1.2.3`）。不得使用 `^`、`~`、`>=`、`<=`、`<`、`>`、`~=` 或 `*`。
- 所有三個下列鎖定檔在任何部署前都必須通過驗證（`uv lock --check`、
  `npm ci --dry-run --ignore-scripts`）。
- `mlflow`（以及 `mlflow-skinny`／`mlflow-tracing`）在整個工作區中**必須**解析為相同
  版本（目前為 `3.11.1`）。
- `npm` 安裝路徑必須不使用 `--legacy-peer-deps` 即成功。如果出現 peer
  衝突，請修正 manifest（將有問題的 pin 升級至 peer-dep 範圍內的版本），
  不要使用逃生用旗標。

**鎖定檔——一律提交以下檔案：**

| 檔案 | 涵蓋範圍 | 驗證 |
|---|---|---|
| `uv.lock` | 整個工作區的 Python 轉移相依項目 | SHA256 雜湊 |
| `frontend/package-lock.json` | 前端 npm 相依項目 | SHA-512 完整性 |
| `packages/genie-space-optimizer/package-lock.json` | GSO UI npm 相依項目 | SHA-512 完整性 |

工作區的根目錄與 `packages/genie-space-optimizer/` 共用單一根 `uv.lock`——任何
workspace-member 呼叫都由 uv 寫入該檔案。特意不提供每個套件各自的 `uv.lock`。

**更新 Python 相依項目：**

```bash
# 1. Edit the exact version in pyproject.toml (root or GSO).
# 2. Refresh the lock.
uv lock --upgrade-package <package-name>
# 3. Regenerate requirements.txt (pip-compatible reference).
uv export --frozen --no-dev --no-hashes --format requirements-txt \
  | grep -v "^-e " > requirements.txt
echo "-e ./packages/genie-space-optimizer" >> requirements.txt
git add pyproject.toml packages/genie-space-optimizer/pyproject.toml uv.lock requirements.txt
```

**更新 npm 相依項目：**

```bash
cd <frontend|packages/genie-space-optimizer>
npm install <package>@<exact-version> --save-exact
git add package.json package-lock.json
```

## 注意事項

- **`CLAUDE.md` 是 `AGENTS.md` 的 symlink**——由 Claude Code 與其他 agent 工具共用的唯一依據。請編輯 `AGENTS.md`；絕不要以個別檔案取代 symlink。
- **`backend/services/prompt_registry.py` 是 re-export**——實際實作位於 `genie_space_optimizer.common.prompt_registry`，讓 GSO 工作（其路徑中沒有 `backend`）與 Workbench webapp 共用唯一依據。可從任一路徑匯入；請編輯 GSO 複本。
- **frontend/dist/ 被 gitignore 但未被 databricksignore**——建置好的 React App 必須同步至工作區才能部署。請在 `databricks sync` 前先建置。
- **`.databricksignore` 排除 `*.md`**，但明確重新納入 `backend/references/schema.md`（create agent 與分析提示在執行階段需要它）。
- **OBO ContextVar 與串流**——對 SSE 端點而言，因回應會延遲串流，`call_next` 後不會清除 ContextVar。串流處理常式會將權杖暫存在 `request.state`，並在產生器內重新設定。
- **IQ Scan 是唯一的分析路徑**——`scanner.py` 透過 `/api/spaces/{id}/scan` 執行 12 項規則式檢查。`routers/analysis.py` 僅處理空間擷取／剖析（`/api/space/fetch`、`/api/space/parse`）及設定——不會執行分析。
- **兩條獨立的最佳化路徑**——Quick Fix（`fix_agent.py`，來自掃描發現，自動套用 JSON 修補）與 Auto-Optimize（`auto_optimize.py` + `packages/genie-space-optimizer/` 中的 GSO engine，完整的基準測試驅動最佳化管線）彼此獨立。
- **Vite proxy**——位於 :5173 的開發前端將 `/api` proxy 至 :8000。在正式環境中，FastAPI 直接從 `frontend/dist/` 提供靜態檔案。
- **需要 Python 3.11+**（`pyproject.toml`）。使用 `uv` 管理相依項目（存在 `uv.lock`）。
- **根目錄的 `package.json`** 僅作為 Databricks Apps 的建置 hook。`postinstall` 不執行任何操作。`build` 會檢查預先建置的 `frontend/dist/index.html`——若存在（由 `deploy.sh` 上傳），就跳過重新建置；若 dist 不存在，則執行 `cd frontend && npm ci && npm run build`。這可讓 CLI 部署快速，同時允許從全新複製內容進行工作區資料夾部署。
- **兩條安裝路徑**——本機終端機安裝使用 `scripts/install.sh`／`scripts/deploy.sh`，最佳化工作由 DABs (`databricks bundle deploy -t app`) 管理。Notebook 安裝使用 `notebooks/install.py`，在 `/Workspace/Users/<user>/.genie-workbench-deploy/<app-name>/app` 下產生來源，並透過 SDK／Jobs API reset/update 語意管理 GSO 工作。正式環境請勿執行 `databricks bundle deploy -t dev`——它會建立帶前綴的孤立工作。
- **需要 Databricks CLI >= 0.297.2**——`preflight.sh` 會自動驗證。
- **`--destroy` 不會移除所有資源**——它會刪除 App 與工作，但留下：Lakebase 資料（`genie` schema）、UC schema/tables（`<catalog>.genie_space_optimizer`）、Genie Space SP 權限、MLflow 實驗及同步資料表。如有需要，請手動清理。
- **必須使用 `databricks workspace import-dir` 明確上傳 `frontend/dist/`**，因為 `databricks sync --full` 只會上傳未被 gitignore 的檔案。
- **`requirements.txt` 被 databricksignore**——平台使用 `uv sync` 而非 `pip install`。若看到 pip 相依性衝突，請確認 `requirements.txt` 位於 `.databricksignore` 中。
- **`MLFLOW_EXPERIMENT_ID` 依工作區而異**——App 啟動時會驗證它；若實驗不存在，會靜默停用追蹤。
- **Lakebase 狀態依 App 執行個體而定**——保持 App 名稱穩定，並透過相同安裝路徑更新（本機使用 `./scripts/deploy.sh --update`，或重新執行 `notebooks/install.py`）。如果建立新的 App 執行個體，請使用全新的 Lakebase 專案；重複使用舊 App 的 Lakebase 專案可能讓 `genie` 資料表／序列由舊 App SP 擁有。

## 覆盤：Claude Skills 與 uv 初始化

本次初始化曾遇到下列問題，後續維護請依此處理：

- **Skills 位置與版本**——Claude Code skills 放在專案根目錄的 `.claude/skills/`，不是 Python 套件的 `src/` 目錄。`.gitignore` 目前會忽略 `.claude`，因此這些 skills 是本機設定；從可信來源同步後，應逐一比對檔案雜湊，避免背景代理或手動搬移造成內容漂移。若未來要讓團隊共用，必須先明確決定是否解除忽略並納入版本控制。
- **`CLAUDE.md` 不可被一般檔案取代**——它是指向 `AGENTS.md` 的 Git symlink。Windows 複製或編輯時要保留 symlink（模式 `120000`），所有規範變更都編輯 `AGENTS.md`。
- **uv 鎖定檔是工作區共用的**——根目錄 `uv.lock` 同時涵蓋 GSO workspace member，不要在 `packages/genie-space-optimizer/` 另建鎖定檔。更新 `pyproject.toml` 後使用 `uv lock --upgrade-package <package-name>`，再執行 `uv sync --frozen`；不要手動修改 `requirements.txt` 或 `uv.lock`。
- **雲端部署不得依賴公司內部套件站**——提交的 `uv.lock` 應使用公開 PyPI registry 與 artifact URL，讓 Databricks Apps 執行 `uv sync --frozen` 時不需要連線至公司內部網路。若本機必須使用公司 proxy，請透過未納入版本控制的 uv 設定或環境變數處理，且不要用該設定重新產生要提交的 `uv.lock`。
- **套件來源回傳損壞 wheel**——若 `uv sync` 出現 ZIP／wheel 標頭錯誤（例如收到 HTML 或代理錯誤頁），先確認實際使用的 index 與快取內容，再清理對應的 uv 快取並重新產生鎖定檔。不要手動改 hash、關閉完整性驗證，或把內部 proxy URL 寫入雲端使用的 `uv.lock`。
- **部署環境限制**——本專案無法以本機 `uvicorn` 或 `npm run dev` 取代 Databricks App；本機只執行離線單元測試與前端建置，OBO、Lakebase、SQL warehouse 及 model serving 的整合測試必須在部署後進行。
- **分支與提交順序**——變更先提交至 `develop`，再切換 `main` 使用 `git merge --no-ff develop`，推送兩個分支後務必切回 `develop`。提交前檢查 `git status`、差異內容與待推送的遠端分支，避免把本機 secrets、未驗證的 skills 或產生物提交出去。

### 覆盤：公開 PyPI 鎖定檔與 Git 發佈（2026-08）

本次將雲端相依項目從公司 Nexus 切換至公開 PyPI 時，確認下列事項：

- **不要刪除 `uv.lock`**——它是 Databricks Apps 執行 `uv sync --frozen` 的可重現依據。正確作法是移除 workspace `pyproject.toml` 中的內部 index 設定，並讓提交的鎖定檔使用公開 PyPI registry 與 `files.pythonhosted.org` artifact URL。
- **本機 index 設定可能污染鎖定檔**——`UV_INDEX_URL` 或未納入版本控制的 uv 設定可能讓重新解析結果指向公司 proxy。即使本機安裝成功，也不能直接將該結果提交給雲端；產生 canonical lock 前，必須確認實際使用的來源。
- **代理回傳 HTML 不代表套件本身損壞**——若出現 invalid metadata、ZIP／wheel 標頭錯誤，先檢查下載內容及 proxy 回應。公司 proxy 可能回傳登入頁或錯誤 HTML；不要關閉 hash 驗證、手動編造 hash，或以錯誤內容覆蓋快取。
- **registry 與 artifact URL 要一起檢查**——只修改 lock 頂端 registry 不足以移除內部依賴，還要搜尋所有 package 的 `sdist` 與 wheel URL。提交前確認 `uv.lock` 不含 Nexus、`pypi-proxy` 或其他內部網域。
- **版本與平台 artifact 必須一併比對**——公開 index 可能列出比鏡像更完整的平台 wheel。重新產生 lock 後，應比較 package 版本、依賴圖及 hash 集合，不要因為 lock 檔變動很多就直接捨棄，也不要只因版本未變就跳過驗證。
- **`uv lock --check` 不是下載測試**——它只能確認專案宣告與鎖定檔一致，不能證明每個 artifact 在雲端可取得；下載能力仍須在可連線至公開 PyPI 的環境執行 `uv sync --frozen` 或透過實際部署確認。
- **Git 發佈要保留可追溯歷史**——先在 `develop` 檢查工作樹並提交，再推送 `develop`；更新本地 `main` 後使用 `git merge --no-ff develop`，推送 `main`，最後 `git checkout develop`。合併前後都要檢查遠端分支差異，避免遺漏提交或誤將未追蹤檔案帶入。

## 平台建置策略

Databricks Apps 平台會偵測根目錄的 `package.json`，並執行 `npm install`，接著執行 `npm run build`。為避免跨平台失敗（macOS 鎖定檔與 Linux 容器不同）及重複建置，根目錄的 `package.json` 設定如下：

- **`postinstall`**：不執行任何操作。在 `npm install` 期間不會叫用巢狀 npm 命令。
- **`build`**：檢查預先建置的 `frontend/dist/index.html`。若存在（由 `deploy.sh` 上傳），跳過重新建置；若 dist 不存在，執行 `cd frontend && npm ci && npm run build`。
- **`start`**：執行 uvicorn（但 `app.yaml` 的 `command` 優先）。

Python 相依項目在平台上使用 `uv sync`（因為 `requirements.txt` 已從 `.databricksignore` 排除）。這會提供含 SHA256 驗證雜湊的乾淨 venv，避免與預先安裝的平台套件（dash、gradio、streamlit 等）衝突。

## 程式碼風格

- 後端：Python、Pydantic models、FastAPI routers，不使用 class-based views
- 前端：React 19 + TypeScript + Tailwind CSS v4 + Vite 7，僅使用 functional components
- `frontend/src/components/ui/` 中的 UI primitives（button、card、badge 等）使用 `class-variance-authority`
- 路徑別名 `@` 對應至 `frontend/src/`（在 `vite.config.ts` 和 `tsconfig.app.json` 中設定）
- 所有 API 路由都以 `/api` 為前綴
- `backend/models.py` 中的 Pydantic models 與 `frontend/src/types/index.ts` 中的 TypeScript mirrors——請保持同步

## 文件

正式文件是 `docs/` 下的 Docusaurus 網站（如下所示）。
較早的扁平 Markdown 文件以歷史快照形式保留在 `docs/archives/`：

- `docs/archives/00-index.md` — 文件中心與目錄
- `docs/archives/03-authentication-and-permissions.md` — OBO 與 SP 雙重驗證模型深入說明
- `docs/archives/04-create-agent.md` — Create Agent：多輪工具呼叫流程
- `docs/archives/07-auto-optimize.md` — GSO 最佳化管線（6 階段 DAG）
- `docs/archives/appendices/A-api-reference.md` — 所有含驗證身分的 API 端點

完整清單請參閱 `docs/archives/00-index.md`。修改驗證、agents 或
最佳化程式碼時，請查閱相關文件以了解設計原則。

### 文件網站 (`docs/`)

一個 Docusaurus 3 網站（Databricks 品牌、預設深色、Tailwind + DM Sans/Mono）
會將文件發佈至 GitHub Pages。這是擁有自己 `package.json` 與 `package-lock.json` 的**獨立 Node 專案**，
與 `frontend/` App 無關。

```bash
cd docs
npm install            # first time (or npm ci against the lockfile)
npm start              # dev server at http://localhost:3000/databricks-genie-workbench/
npm run build          # production build into docs/build
npm run serve          # serve the production build locally
npm run typecheck      # tsc
```

- 內容位於 `docs/docs/`，分組為 `getting-started/`、`features/`、
  `platform/`、`reference/`。側邊欄會從資料夾樹狀結構自動產生
  （`_category_.json` 設定每個分類的標籤／順序）。
- `src/pages/index.tsx`——自訂登陸頁面；`src/css/custom.css`——Databricks
  色彩 token 與字型覆寫；`docusaurus.config.ts`——導覽列、外掛
  （Mermaid、lunr search、image zoom、llms-txt）。`url`／`baseUrl` 衍生自
  `ORG`／`REPO` 常數（`https://<org>.github.io/databricks-genie-workbench/`）。
- **部署狀態仍在變動。** 目前沒有 `gh-pages` 分支，也沒有文件
  CI workflow（GitHub Actions 的 docs-deploy workflow 已移除）。GitHub Pages
  目前在組織層級停用；啟用 Pages-via-Actions 的基礎架構要求仍待處理。在此之前，網站會在本機建置（`npm run build`），並從 `documentation` 分支預覽。Pages 重新啟用後，`npm run deploy`（`docusaurus deploy`）會將建置內容推送至 `gh-pages`。

**此網站源自扁平文件的移植版本，目前已封存於 `docs/archives/`。**
`docs/docs/` 下的 Docusaurus 網站是正式來源——請直接編輯它。
`docs/archives/*.md` 檔案是固定的歷史快照，不再保持同步
（例如 `docs/docs/features/create-agent.md` 已取代
`docs/archives/04-create-agent.md`）。

## 參考資料

**修改任何 Genie Space 設定、schema 處理或空間建立／最佳化程式碼前，您必須先使用 `WebFetch` 讀取下列相關參考資料。**

- **Genie Space `serialized_space` schema**：https://docs.databricks.com/aws/en/genie/conversation-api#understanding-the-serialized_space-field — Genie API 的權威欄位名稱。修正代理程式提示（`backend/prompts.py`）與本機 schema 參考（`backend/references/schema.md`）必須與此一致。
  - 修改前請閱讀：`fix_agent.py`、`create_agent.py`、`genie_client.py`、`references/schema.md`
- **Genie Space validation rules**：https://docs.databricks.com/aws/en/genie/conversation-api#validation-rules-for-serialized_space — ID 格式（32 字元小寫十六進位）、排序要求、唯一性限制及大小限制。修正代理程式（`backend/services/fix_agent.py`）會在套用修補前透過 `_sanitize_ids()` 清理 ID。
  - 修改前請閱讀：`fix_agent.py`（`_sanitize_ids`）、`genie_creator.py`、`create_agent_tools.py`
- **Genie Space best practices**：https://docs.databricks.com/aws/en/genie/best-practices — 關於空間設計、資料表選擇、指示及 SQL 片段的官方指南。
  - 修改前請閱讀：`scanner.py`（評分規則）、`prompts_create/`、`plan_builder.py`
- **GSL instruction schema（近期）**：`docs/archives/gsl-instruction-schema.md` — Create Agent 與 Fix Agent 必須遵循的 `instructions.text_instructions[0].content` 區段詞彙與格式規則。修改 Create Agent 或 Fix Agent 提示前，您必須先閱讀此文件。
  - 修改前請閱讀：`backend/services/plan_builder.py`（Create Agent 平行產生提示）、`backend/prompts_create/_plan.py`（Create Agent 計畫步驟提示範本）、`backend/prompts.py`（Fix Agent 提示）、`backend/services/fix_agent.py`、`backend/services/create_agent_tools.py`
