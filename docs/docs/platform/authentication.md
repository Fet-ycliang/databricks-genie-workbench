---
sidebar_position: 1
description: "OBO 與 Service Principal 雙重身分模型、觸發流程與必要的 GRANT。"
---

# 驗證與權限

本文件是 Genie Workbench 身分與授權運作方式的權威參考。應用程式使用**雙重身分模型**：互動操作使用已登入使用者的 token，背景工作與 API fallback 使用應用程式的 Service Principal（SP）。

## 概觀

```mermaid
flowchart LR
    browser["Browser"] --> proxy["Reverse Proxy"]
    proxy -->|"injects x-forwarded-access-token"| backend["FastAPI Backend"]
    backend -->|"reads header → ContextVar"| obo["OBO WorkspaceClient<br/>(per-request)"]
    backend --> sp["SP WorkspaceClient<br/>(singleton · platform env vars)"]
    classDef box font-size:20px;
    class browser,proxy,backend,obo,sp box;
```

## OBO（On-Behalf-Of）驗證

### 運作方式

1. Databricks Apps 平台透過 SSO 驗證使用者，並在每個要求的 `x-forwarded-access-token` HTTP header 中轉送其 OAuth access token。

2. `backend/main.py` 中的 `OBOAuthMiddleware` 攔截所有 `/api/*` 要求，並呼叫 `backend/services/auth.py` 的 `set_obo_user_token(token)`。

3. `set_obo_user_token()` 使用使用者 token 建立設定為 `auth_type="pat"` 的 `WorkspaceClient`。它儲存在 Python `ContextVar` 中，因此限定於目前要求。

   :::note
   明確指定 `auth_type="pat"` 是必要的，因為 Databricks Apps 環境為 SP 設定了 `DATABRICKS_CLIENT_ID`／`DATABRICKS_CLIENT_SECRET`。若未指定，SDK 會預設使用 OAuth M2M，而非使用者 token。
   :::

4. 所有下游服務呼叫都使用 `get_workspace_client()`；若已設定，它會傳回 OBO client，否則 fallback 至 SP singleton。

### SSE 串流注意事項

對 Create Agent 的 Server-Sent Events 端點而言，middleware 中的 `ContextVar` 在 `call_next` 後**不會**清除。這是因為回應本文會以 lazy 方式串流——generator 在 middleware 返回後執行。串流 handler 將原始 token 暫存於 `request.state.user_token`，並在 generator 函式中重新設定。

### OBO 保護的內容

使用者只能與其具備存取權限的資源互動：
- **Unity Catalog**：使用者可見的 catalog、schema、table
- **Genie Agent**：只有使用者可管理的 Agent
- **SQL Warehouse**：查詢以使用者身分執行
- **Genie Agent 建立／修改**：Agent 以使用者身分建立與修補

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

此 fallback 要能運作，SP 必須對每個 Genie Agent 具備 **CAN_MANAGE**。

#### 2. 最佳化工作執行

Auto-Optimize 管線以 Lakeflow Job 執行——這是長時間執行的多工作 DAG。Lakeflow Job 在具有固定 `run_as` 身分的獨立環境中執行。沒有機制能將使用者的短效 OAuth token 轉送至可能執行數分鐘的背景工作。

工作設定為以應用程式 SP `run_as`。啟動時，`backend/main.py` 的 `_ensure_gso_job_run_as()` 會驗證並更新工作 `run_as`，使其符合目前的應用程式 SP。

#### 3. GSO Delta 資料表操作

最佳化器狀態資料表（`GSO_CATALOG.GSO_SCHEMA` 下的 12 個 Delta 資料表）的讀寫使用 SP，因為這些資料表由 SP 擁有且不限定使用者。

## 最佳化觸發流程

使用者觸發 Auto-Optimize 時，應用程式會依嚴謹順序使用**兩種**身分：

```mermaid
%%{init: {'flowchart': {'wrappingWidth': 250}}}%%
flowchart TB
    subgraph r1 [" "]
        direction LR
        click(["User clicks Optimize"]) --> trigger["POST /api/auto-optimize/trigger"] --> s1["1 · user_can_edit_space (OBO)<br/>verify CAN_EDIT / CAN_MANAGE<br/>— reject if unauthorized"]
    end
    subgraph r2 [" "]
        direction LR
        s2["2 · fetch_space_config<br/>OBO first, then SP fallback"] --> s3["3 · fetch_uc_metadata (OBO)<br/>respects user visibility"] --> s4["4 · sp_can_manage_space (SP)<br/>reject if SP lacks access"]
    end
    subgraph r3 [" "]
        direction LR
        s5["5 · wh_create_run (OBO)<br/>insert run row in Delta"] --> s6["6 · submit_optimization (SP)<br/>jobs.run_now() → Lakeflow Job"] --> s7["7 · 6-task DAG executes (SP)<br/>preflight → baseline →<br/>enrichment → lever_loop →<br/>finalize → deploy"]
    end
    r1 --> r2 --> r3
    style r1 fill:none,stroke:none
    style r2 fill:none,stroke:none
    style r3 fill:none,stroke:none
```

**來源：** `packages/genie-space-optimizer/src/genie_space_optimizer/integration/trigger.py` — `trigger_optimization()`

## 要求的 OAuth Scopes

`app.yaml` 中的 `user_api_scopes` 為使用者的 OBO token 要求下列 scope：

| Scope | 用途 |
|-------|---------|
| `sql` | 透過 warehouse 執行 SQL 查詢 |
| `dashboards.genie` | 存取 Genie Agent API |
| `serving.serving-endpoints` | 呼叫 model serving 端點（LLM） |
| `catalog.catalogs:read` | 瀏覽 Unity Catalog catalog |
| `catalog.schemas:read` | 瀏覽 Unity Catalog schema |
| `catalog.tables:read` | 瀏覽 Unity Catalog table |
| `files.files` | 存取工作區檔案 |
| `iam.access-control:read` | 讀取 ACL 以進行權限檢查 |

若工作區或使用者的 OAuth 同意未授予所有 scope，應用程式會妥善降級——SP fallback 會處理最常見的缺口（`dashboards.genie`）。

## 必要的 SP 權限

### 每個 Genie Agent

| 權限 | 用途 |
|-----------|---------|
| `CAN_MANAGE` | 使用者 token 缺少 Genie scope 時的 API fallback；在 GSO 管線期間套用最佳化修補程式 |

可透過 Genie Agent 分享 UI 或安裝程式授予（`scripts/install.sh` 會自動處理）。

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

SP 需要完整存取最佳化器狀態 schema（`<GSO_CATALOG>.genie_space_optimizer`）：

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

部署期間會由 `scripts/grant_permissions.py` 自動授予這些權限。

## 完整權限邊界

| 操作 | 身分 | 程式碼參考 | 原因 |
|-----------|----------|---------------|-----------|
| 瀏覽 Genie Agent、UC catalog／schema／table | OBO（使用者） | `services/uc_client.py`、`routers/create.py` | 使用者只能看到其可存取的內容 |
| Genie API——取得／列出 Agent | OBO → SP fallback | `services/genie_client.py` `_is_scope_error()` | 使用者 token 可能缺少 `dashboards.genie` scope |
| 建立 Agent——工具、SQL、Agent 建立 | OBO（使用者） | `services/create_agent.py`、`services/create_agent_tools.py` | Agent 以使用者身分建立 |
| 觸發最佳化——權限檢查 | OBO（使用者） | `integration/trigger.py` `user_can_edit_space()` | 驗證使用者具備 CAN_EDIT／CAN_MANAGE |
| 觸發最佳化——SP 資格檢查 | SP | `integration/trigger.py` `sp_can_manage_space()` | 驗證 SP 可管理 Agent |
| 提交最佳化工作 | SP | `backend/job_launcher.py` `submit_optimization()` | `jobs.run_now()` 需要 SP |
| 執行最佳化工作（6 工作 DAG） | SP（run_as） | `backend/job_launcher.py` `ensure_job_run_as()` | Lakeflow Job 沒有 OBO 機制 |
| GSO Delta 資料表讀寫 | SP | `routers/auto_optimize.py` `_delta_query()` | 最佳化器狀態資料表由 SP 擁有 |
| Lakebase 持久化 | SP | `services/lakebase.py` | 應用程式層級儲存，不限定使用者 |
| IQ Scan | OBO（使用者）→ GSO 資料使用 SP | `services/scanner.py` | 透過 OBO 取得 Space；透過 SP 取得 GSO 執行資料 |
| 套用最佳化結果 | OBO（使用者） | `routers/auto_optimize.py` `/runs/{id}/apply` | 變更以使用者身分套用 |

## 安全性考量

1. **執行前授權** — 提交任何最佳化工作前，使用者必須對 Genie Agent 具備 `CAN_EDIT` 或 `CAN_MANAGE`。此檢查使用使用者的 OBO token，而非 SP。

2. **驗證 SP 資格** — 即使使用者已獲授權，SP 也必須對 Agent 具備 `CAN_MANAGE`。若 SP 缺少存取權，會以清楚的錯誤拒絕觸發。

3. **SP 最小權限** — SP 只需具備參照資料 schema 的讀取權（用於基準測試）與 GSO 狀態 schema 的管理權，不需要 workspace-admin 權限。

4. **不將 token 轉送至工作** — 此設計刻意不將使用者 token 傳入背景工作。短效 OAuth token 可能在長時間 DAG 執行期間過期，而將使用者認證資料儲存在工作參數中會造成安全風險。

5. **稽核軌跡** — 觸發使用者的電子郵件會記錄在最佳化執行中繼資料中；即使工作以 SP 執行，仍能提供可追溯性。

## 相關文件

- [架構概觀](/docs/getting-started/architecture-overview) — 系統元件
- [Auto-Optimize](/docs/features/auto-optimize) — 以 SP 執行的最佳化管線
- [部署指南](/docs/getting-started/deployment-guide) — 部署期間如何授予 SP 權限
- [API 參考](/docs/reference/api) — 每個端點的驗證身分
