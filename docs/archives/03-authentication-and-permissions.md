# 驗證與權限

本文件是 Genie Workbench 身分與授權運作方式的權威參考。應用程式使用**雙重身分模型**：互動操作使用已登入使用者的 token，背景工作與 API fallback 使用應用程式的 Service Principal（SP）。

## 概觀

```
┌──────────────────────────────────────────────────────────────────┐
│                        Databricks Apps                           │
│                                                                  │
│   Browser ──▶ Reverse Proxy ──▶ FastAPI Backend                  │
│                  │                    │                           │
│                  │ injects            │ reads header              │
│                  │ x-forwarded-       │ stores in ContextVar      │
│                  │ access-token       │                           │
│                  ▼                    ▼                           │
│            User's OAuth       OBO WorkspaceClient                │
│            Token               (per-request)                     │
│                                                                  │
│                               SP WorkspaceClient                 │
│                                (singleton, from                  │
│                                 platform env vars)               │
└──────────────────────────────────────────────────────────────────┘
```

## OBO（On-Behalf-Of）驗證

### 運作方式

1. Databricks Apps 平台透過 SSO 驗證使用者，並在每個要求的 `x-forwarded-access-token` HTTP header 中轉送其 OAuth access token。

2. `backend/main.py` 中的 `OBOAuthMiddleware` 攔截所有 `/api/*` 要求，並呼叫 `backend/services/auth.py` 的 `set_obo_user_token(token)`。

3. `set_obo_user_token()` 使用使用者 token 建立設定為 `auth_type="pat"` 的 `WorkspaceClient`。它儲存在 Python `ContextVar` 中，因此限定於目前要求。

   > 明確指定 `auth_type="pat"` 是必要的，因為 Databricks Apps 環境為 SP 設定了 `DATABRICKS_CLIENT_ID`／`DATABRICKS_CLIENT_SECRET`。若未指定，SDK 會預設使用 OAuth M2M，而非使用者 token。

4. 所有下游服務呼叫都使用 `get_workspace_client()`；若已設定，它會傳回 OBO client，否則 fallback 至 SP singleton。

### SSE 串流注意事項

對 Create Agent 的 Server-Sent Events 端點而言，middleware 中的 `ContextVar` 在 `call_next` 後**不會**清除。這是因為回應本文會以 lazy 方式串流——generator 在 middleware 返回後執行。串流 handler 將原始 token 暫存於 `request.state.user_token`，並在 generator 函式中重新設定。

### OBO 保護的內容

使用者只能與其具備存取權限的資源互動：
- **Unity Catalog**：使用者可見的 catalog、schema、table
- **Genie Space**：只有使用者可管理的 Space
- **SQL Warehouse**：查詢以使用者身分執行
- **Space 建立／修改**：Space 以使用者身分建立與修補

## Service Principal（SP）

### Singleton client

`backend/services/auth.py` 中的 `get_service_principal_client()` 一律傳回 SP singleton——以平台環境變數（`DATABRICKS_CLIENT_ID`、`DATABRICKS_CLIENT_SECRET`、`DATABRICKS_HOST`）初始化的 `WorkspaceClient`。在 Databricks Apps 上，這是應用程式自己的 SP。

### SP 的使用時機

SP 用於三種情境：

#### 1. Genie API scope fallback

部分使用者 OAuth token 缺少 `dashboards.genie` scope，即使它列在 `app.yaml` 的 `user_api_scopes` 中。當 `backend/services/genie_client.py` 的 `get_genie_space()` 或 `list_genie_spaces()` 捕捉到 scope 錯誤時，會透明地使用 SP 重試：

```python
def _is_scope_error(e: Exception) -> bool:
    msg = str(e).lower()
    return "scope" in msg or "insufficient_scope" in msg
```

此 fallback 要能運作，SP 必須對每個 Genie Space 具備 **CAN_MANAGE**。

#### 2. 最佳化工作執行

Auto-Optimize 管線以 Lakeflow Job 執行——這是長時間執行的多工作 DAG。Lakeflow Job 在具有固定 `run_as` 身分的獨立環境中執行。沒有機制能將使用者的短效 OAuth token 轉送至可能執行數分鐘的背景工作。

工作設定為以應用程式 SP `run_as`。啟動時，`backend/main.py` 的 `_ensure_gso_job_run_as()` 會驗證並更新工作 `run_as`，使其符合目前的應用程式 SP。

#### 3. GSO Delta 資料表操作

最佳化器狀態資料表（`GSO_CATALOG.GSO_SCHEMA` 下的 12 個 Delta 資料表）的讀寫使用 SP，因為這些資料表由 SP 擁有且不限定使用者。

## 最佳化觸發流程

使用者觸發 Auto-Optimize 時，應用程式會依嚴謹順序使用**兩種**身分：

```
User clicks "Optimize"
        │
        ▼
POST /api/auto-optimize/trigger
        │
        ▼
┌───────────────────────────────┐
│ 1. user_can_edit_space(OBO)   │◀── Verify user has CAN_EDIT/CAN_MANAGE
│    Reject if unauthorized     │
└───────────┬───────────────────┘
            ▼
┌───────────────────────────────┐
│ 2. fetch_space_config         │◀── Try OBO first, then SP fallback
│    Snapshot the space config  │
└───────────┬───────────────────┘
            ▼
┌───────────────────────────────┐
│ 3. fetch_uc_metadata(OBO)     │◀── Column/tag metadata respects user visibility
└───────────┬───────────────────┘
            ▼
┌───────────────────────────────┐
│ 4. sp_can_manage_space(SP)    │◀── Verify SP has CAN_MANAGE
│    Reject if SP lacks access  │
└───────────┬───────────────────┘
            ▼
┌───────────────────────────────┐
│ 5. wh_create_run(OBO)         │◀── Insert run row in Delta (user identity)
└───────────┬───────────────────┘
            ▼
┌───────────────────────────────┐
│ 6. submit_optimization(SP)    │◀── jobs.run_now() as SP
│    → Lakeflow Job submitted   │
└───────────┬───────────────────┘
            ▼
┌───────────────────────────────┐
│ 7. 6-task DAG executes as SP  │
│    (preflight → baseline →    │
│     enrichment → lever_loop → │
│     finalize → deploy)        │
└───────────────────────────────┘
```

**來源：** `packages/genie-space-optimizer/src/genie_space_optimizer/integration/trigger.py` — `trigger_optimization()`

## 要求的 OAuth Scopes

`app.yaml` 中的 `user_api_scopes` 為使用者的 OBO token 要求下列 scope：

| Scope | 用途 |
|-------|---------|
| `sql` | 透過 warehouse 執行 SQL 查詢 |
| `dashboards.genie` | Access Genie Space API |
| `serving.serving-endpoints` | 呼叫 model serving 端點（LLM） |
| `catalog.catalogs:read` | 瀏覽 Unity Catalog catalog |
| `catalog.schemas:read` | 瀏覽 Unity Catalog schema |
| `catalog.tables:read` | 瀏覽 Unity Catalog table |
| `files.files` | 存取工作區檔案 |

若工作區或使用者的 OAuth 同意未授予所有 scope，應用程式會妥善降級 — the SP fallback handles the most common gap (`dashboards.genie`).

## 必要的 SP 權限

### 每個 Genie Space

| 權限 | 用途 |
|-----------|---------|
| `CAN_MANAGE` | 使用者 token 缺少 Genie scope 時的 API fallback；在 GSO 管線期間套用最佳化修補程式 |

Grant via the Genie Space sharing UI or through an installer. `scripts/install.sh` handles this for the local terminal path, and `notebooks/install.py` grants visible Genie Spaces for the Databricks notebook path.

### 每個參照的資料 schema

| 權限 | 用途 |
|-----------|---------|
| `USE_CATALOG` | 存取包含該 schema 的 catalog |
| `USE_SCHEMA` | 存取 schema |
| `SELECT` | 在最佳化基準期間讀取資料表資料 |

```sql
GRANT USE_CATALOG ON CATALOG <catalog> TO `<service-principal-name>`;
GRANT USE_SCHEMA ON SCHEMA <catalog>.<schema> TO `<service-principal-name>`;
GRANT SELECT ON SCHEMA <catalog>.<schema> TO `<service-principal-name>`;
```

### GSO optimizer schema

SP 需要完整存取最佳化器狀態 schema (`<GSO_CATALOG>.genie_space_optimizer`):

| 權限 | 用途 |
|-----------|---------|
| `USE_CATALOG` | 存取 catalog |
| `USE_SCHEMA` | 存取 schema |
| `SELECT` | 讀取最佳化器狀態資料表 |
| `MODIFY` | 寫入最佳化器狀態資料表 |
| `CREATE_TABLE` | 第一次執行時建立狀態資料表 |
| `CREATE_FUNCTION` | 需要時建立 UDF |
| `CREATE_MODEL` | MLflow 模型註冊 |
| `CREATE_VOLUME` | 成品儲存 |
| `EXECUTE` | 執行函式 |
| `MANAGE` | Schema 管理 |

These are granted automatically during deployment. The local terminal path uses `scripts/grant_permissions.py`; the notebook path uses the shared `scripts.deploy_lib.uc` implementation.

## Installer Permissions

The two install paths — `scripts/install.sh` + `scripts/deploy.sh` (local terminal) and `notebooks/install.py` (Databricks notebook) — both create and configure resources across Databricks Apps, Unity Catalog, Lakebase, MLflow, Jobs, and the workspace filesystem. **The person running the installer typically needs workspace-admin equivalents**, because no single non-admin role spans all of the actions below. Non-admins can install only if they hold every entitlement listed.

This is distinct from the runtime identities documented above: installer permissions are needed once, at install time, to provision and grant. Day-to-day operation only uses the OBO user token and the app SP.

### Required entitlements for the installer

| Area | Required permission |
|------|---------------------|
| Databricks Apps | Workspace entitlement to create apps; `CAN_MANAGE` on the app after it is created |
| Workspace files | Write on your workspace home (`/Workspace/Users/<you>/...`) for `databricks sync`, `workspace import-dir`, bundle state, and the notebook installer's generated source folder |
| SQL Warehouse | `CAN_USE` on the configured warehouse (used for UC DDL during install) |
| Unity Catalog (target catalog) | `USE CATALOG` on the catalog and `CREATE SCHEMA` (or catalog ownership). Either ownership of the catalog or `MANAGE` on the new schema is needed to grant the app SP |
| UC schema (`<catalog>.genie_space_optimizer`) | `CREATE TABLE`, `CREATE VOLUME`, and `MANAGE` after the schema is created |
| Lakebase | Lakebase Autoscaling project creation entitlement; ownership of the project to create roles and run `GRANT CONNECT, CREATE ON DATABASE databricks_postgres` |
| MLflow | Workspace files write at the experiment path (default `/Shared/genie-workbench-agent-tracing`); workspace admin to enable Prompt Registry if it is disabled (required by Auto-Optimize) |
| Jobs (GSO optimization job) | Jobs create entitlement; `CAN_MANAGE` on the resulting job and on the bundle workspace directory |
| Genie Spaces (optional grants) | `CAN_MANAGE` on each space the installer grants the app SP access to |
| Model Serving | The configured `LLM_MODEL` endpoint must exist and be callable by both the installer (validation) and the app SP at runtime |

### Install step → permission map

| Install step | Code reference | Required installer permission |
|--------------|----------------|-------------------------------|
| Create the Databricks App | `scripts/deploy.sh` step 3, `scripts/deploy_lib/apps.py` | Apps create entitlement |
| Patch app OAuth scopes and resources | `scripts/deploy.sh` step 7 (`databricks apps update`), `scripts/deploy_lib/apps.py` | `CAN_MANAGE` on the app |
| Sync app source to workspace | `databricks sync --full`, `databricks workspace import-dir` (local path); `scripts/deploy_lib/workspace_source.py` (notebook path) | Write on `/Workspace/Users/<you>/...` |
| Create UC schema, volume, GSO state tables | `scripts/grant_permissions.py`, `scripts/deploy_lib/uc.py` `ensure_uc_objects_and_grants()` | `USE CATALOG` + `CREATE SCHEMA` on the catalog; `CREATE VOLUME` + `CREATE TABLE` on the new schema |
| Grant SP privileges on UC schema/volume | `scripts/deploy_lib/uc.py` `grant_schema_privileges()` / `grant_volume_privileges()` | Catalog/schema ownership or `MANAGE` privilege |
| Create the Lakebase Autoscaling project | `scripts/setup_lakebase.py`, `scripts/deploy_lib/lakebase.py` `ensure_project()` | Lakebase project creation entitlement |
| Create Postgres role for the app SP | `scripts/deploy_lib/lakebase.py` `ensure_role()` | Lakebase project ownership |
| `GRANT CONNECT, CREATE ON DATABASE databricks_postgres` to the app SP | `scripts/deploy_lib/lakebase.py` `grant_database_permissions()` | Role with `GRANT` on the Lakebase database (effectively project owner / superuser) |
| Create or look up MLflow experiment for tracing (optional) | `scripts/install.sh` step 6; dormant in the notebook installer | Workspace files write at the experiment path |
| Probe / require MLflow Prompt Registry for Auto-Optimize | `backend/routers/auto_optimize.py` (Prompt Registry probe) | Workspace admin to enable Prompt Registry on the workspace if it is not already on |
| Build and deploy the GSO optimization job | `databricks bundle deploy -t app` (local), `scripts/deploy_lib/gso_job.py` (notebook) | Jobs create entitlement; write on the bundle workspace directory |
| Set GSO job ACL (owner=installer, SP=`CAN_MANAGE`, users=`CAN_VIEW`) | `scripts/deploy.sh` step 6 (`PUT /api/2.0/permissions/jobs/<id>`) | `CAN_MANAGE` on the job |
| Grant SP `CAN_MANAGE` on the bundle workspace directory | `scripts/deploy.sh` step 6, `scripts/deploy_lib/gso_job.py` `grant_directory_permissions()` | `CAN_MANAGE` on the directory |
| Grant SP `CAN_MANAGE` on existing Genie Spaces (automatic in notebook, prompted in local installer) | `scripts/install.sh` step 12, `scripts/deploy_lib/genie_spaces.py` `grant_can_manage_on_space()` | `CAN_MANAGE` on each selected space |

### Pre-flight checks today

The installer runs lightweight pre-flight checks before deploying:

- `scripts/preflight.sh` validates CLI version, profile authentication, warehouse `CAN_USE`, catalog access, and app state.
- A deeper permission audit (MLflow, LLM serving, UC, Lakebase) is tracked under the Pre-Flight Permissions Check epic (issue #115) and is not yet implemented.

If a step fails because of a missing permission, the installer reports the underlying API error and stops. Re-run the installer after the missing grant is in place — there is no automated recovery path.

### Note on the user's `dashboards.genie` OAuth scope

`dashboards.genie` is requested in `app.yaml` `user_api_scopes`, but it is granted at the user's OAuth consent screen on first sign-in, not by the installer. If a user denies that scope or the workspace strips it, the SP fallback in `services/genie_client.py` handles the gap transparently. The installer does not (and cannot) grant this on the user's behalf.

## 完整權限邊界

| 操作 | 身分 | 程式碼參考 | 原因 |
|-----------|----------|---------------|-----------|
| Browse Genie Spaces, UC catalogs/schemas/tables | OBO (user) | `services/uc_client.py`, `routers/create.py` | User sees only what they have access to |
| Genie API — fetch/list spaces | OBO → SP fallback | `services/genie_client.py` `_is_scope_error()` | User token may lack `dashboards.genie` scope |
| Create Agent — tools, SQL, space creation | OBO (user) | `services/create_agent.py`, `services/create_agent_tools.py` | Space created under user identity |
| 觸發最佳化——權限檢查 | OBO（使用者） | `integration/trigger.py` `user_can_edit_space()` | 驗證使用者具備 CAN_EDIT／CAN_MANAGE |
| Trigger optimization — SP entitlement check | SP | `integration/trigger.py` `sp_can_manage_space()` | Verify SP can manage the space |
| 提交最佳化工作 | SP | `backend/job_launcher.py` `submit_optimization()` | `jobs.run_now()` 需要 SP |
| 執行最佳化工作（6 工作 DAG） | SP（run_as） | `backend/job_launcher.py` `ensure_job_run_as()` | Lakeflow Job 沒有 OBO 機制 |
| GSO Delta 資料表讀寫 | SP | `routers/auto_optimize.py` `_delta_query()` | 最佳化器狀態資料表由 SP 擁有 |
| Lakebase 持久化 | SP | `services/lakebase.py` | 應用程式層級儲存，不限定使用者 |
| IQ Scan | OBO（使用者）→ GSO 資料使用 SP | `services/scanner.py` | 透過 OBO 取得 Space；透過 SP 取得 GSO 執行資料 |
| 套用最佳化結果 | OBO（使用者） | `routers/auto_optimize.py` `/runs/{id}/apply` | 變更以使用者身分套用 |

## 安全性考量

1. **執行前授權** — the user must have `CAN_EDIT` or `CAN_MANAGE` on the Genie Space before any optimization job is submitted. This check happens with the user's OBO token, not the SP.

2. **驗證 SP 資格** — even if the user is authorized, the SP must also have `CAN_MANAGE` on the space. If the SP lacks access, the trigger is rejected with a clear error.

3. **SP 最小權限** — the SP only needs read access to referenced data schemas (for benchmarking) and manage access to the GSO state schema. It does not need workspace-admin privileges.

4. **不將 token 轉送至工作** — the design intentionally does not pass user tokens into background jobs. Short-lived OAuth tokens would expire during long-running DAGs, and storing user credentials in job parameters would be a security risk.

5. **稽核軌跡** — the triggering user's email is recorded in the optimization run metadata, providing traceability even though the job executes as the SP.

## 相關文件

- [Architecture Overview](02-architecture-overview.md) — system components
- [Auto-Optimize](07-auto-optimize.md) — the optimization pipeline that runs under SP
- [Deployment Guide](08-deployment-guide.md) — how SP permissions are granted during deploy
- [API Reference](appendices/A-api-reference.md) — per-endpoint auth identity
