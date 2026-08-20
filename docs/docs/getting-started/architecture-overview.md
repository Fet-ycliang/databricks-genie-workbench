---
sidebar_position: 2
description: "後端、前端、GSO 套件、資料流程與 SSE 串流。"
---

# 架構概觀

Genie Workbench 是以 [Databricks App](https://docs.databricks.com/aws/en/dev-tools/databricks-apps/) 部署的全端應用程式。本文件說明主要元件、元件間互動及彼此之間的資料流程。

## 高階架構

```mermaid
%%{init: {'flowchart': {'wrappingWidth': 330, 'rankSpacing': 16, 'subGraphTitleMargin': {'top': 16, 'bottom': 10}}, 'themeVariables': {'fontSize': '24px'}}}%%
flowchart TB
    subgraph platform["Databricks Apps Platform"]
        direction TB
        pTop[" "]
        proxy["Reverse Proxy (OBO)<br/>x-forwarded-access-token injection"]
        subgraph backend["FastAPI Backend (uvicorn)"]
            direction TB
            subgraph bRow[" "]
                direction LR
                subgraph bRouters["Routers"]
                    rContent["analysis · spaces · admin<br/>auth · create · auto_optimize"]
                end
                subgraph bServices["Services"]
                    sContent["auth · genie · llm<br/>lakebase · scanner"]
                end
                subgraph bStatic["Static File Server"]
                    stContent["assets · fonts · favicon"]
                end
                bRouters ~~~ bServices ~~~ bStatic
            end
        end
        subgraph ext["External Services"]
            direction TB
            subgraph eRow1[" "]
                direction LR
                genie["Genie API"] ~~~ uc["Unity Catalog"] ~~~ wh["SQL Warehouse"] ~~~ ms["Model Serving"]
            end
            subgraph eRow2[" "]
                direction LR
                lb["Lakebase"] ~~~ mlflow["MLflow"] ~~~ delta["Delta (GSO state)"]
            end
            eRow1 ~~~ eRow2
        end
        pTop ~~~ proxy
        proxy ---> backend
        backend ---> ext
    end

    style bRow fill:none,stroke:none
    style pTop fill:none,stroke:none
    style eRow1 fill:none,stroke:none
    style eRow2 fill:none,stroke:none

    class platform gw-l0
    class backend,ext gw-l1
    class bRouters,bServices,bStatic gw-l2
    class proxy,rContent,sContent,stContent,genie,uc,wh,ms,lb,mlflow,delta gw-node
```

## 後端結構

後端是 FastAPI 應用程式（`backend/main.py`），提供 REST API 端點，並以靜態檔案提供建置後的 React 前端。

### 進入點（`backend/main.py`）

- 在所有 `/api/*` 路由註冊用於使用者身分的 `OBOAuthMiddleware`
- 以各自的前置字串掛載 router
- 將 `frontend/dist/` 作為靜態檔案提供（SPA fallback 至 `index.html`）
- 啟動時透過 `_ensure_gso_job_run_as()` 確保 GSO 工作的 `run_as` 符合應用程式的 SP

### Router

| Router | 前置字串 | 用途 |
|--------|--------|---------|
| `analysis.py` | `/api` | Space 取得／剖析、應用程式設定、驗證偵錯 |
| `spaces.py` | `/api` | Space 清單、掃描、歷史記錄與加星號 |
| `admin.py` | `/api/admin` | 組織範圍儀表板、排行榜與警示 |
| `auth.py` | `/api/auth` | 目前使用者資訊、健康狀態檢查 |
| `create.py` | `/api/create` | Create Agent 聊天、UC 探索、精靈與 Session 管理 |
| `auto_optimize.py` | `/api/auto-optimize` | GSO 觸發、執行管理、結果、修補程式與建議 |

完整端點清單請參閱[附錄 A：API 參考](/docs/reference/api)。

### 服務

| 服務 | 檔案 | 用途 |
|---------|------|---------|
| Auth | `services/auth.py` | OBO `ContextVar` 管理、SP singleton 與 `WorkspaceClient` factory |
| Genie Client | `services/genie_client.py` | Genie API：取得 Space、列出 Space，以及 scope 錯誤時的 SP fallback |
| Scanner | `services/scanner.py` | 規則式 IQ 評分（12 項檢查、3 個成熟度層級） |
| Create Agent | `services/create_agent.py` | 用於建立 Agent 的多回合工具呼叫 LLM Agent |
| Create Agent Tools | `services/create_agent_tools.py` | 工具定義：UC 探索、SQL 與設定產生 |
| Create Agent Session | `services/create_agent_session.py` | Session 持久化（L1 記憶體內 + L2 Lakebase） |
| Plan Builder | `services/plan_builder.py` | 跨 5 個區段的平行 LLM 計畫產生 |
| LLM Utils | `services/llm_utils.py` | 透過 Databricks model serving 的 OpenAI 相容 LLM client |
| UC Client | `services/uc_client.py` | Unity Catalog 瀏覽（catalog、schema、table） |
| Lakebase | `services/lakebase.py` | 具記憶體內 fallback 的 PostgreSQL 持久化 |
| GSO Lakebase | `services/gso_lakebase.py` | 從 Lakebase 讀取 GSO 同步資料表 |

### Prompt 範本

- `backend/prompts/` — 分析用範本
- `backend/prompts_create/` — Create Agent 的模組化範本（步驟偵測、system prompt、工具指示）
- `backend/references/schema.md` — Genie Space JSON schema 參考（執行階段需要）

## 前端結構

前端是使用 Vite 建置的 React 19 + TypeScript + Tailwind CSS v4 應用程式。

### 導覽

`App.tsx` 使用 React state（而非 router library）在四個檢視之間切換：

| 檢視 | 元件 | 說明 |
|------|-----------|-------------|
| `list` | `SpaceList` | 以 IQ 分數瀏覽與搜尋 Genie Agent |
| `detail` | `SpaceDetail` | Space 詳細資料，含 Score、Optimize、History 索引標籤 |
| `admin` | `AdminDashboard` | 組織範圍統計、排行榜與警示 |
| `create` | `CreateAgentChat` | 用於建立新 Genie Agent 的對話式 Agent |

### 元件組織

- `components/ui/` — 使用 `class-variance-authority` 的設計系統基元（button、card、badge 等）
- `components/auto-optimize/` — GSO 最佳化 UI 的 24 個元件
- `pages/` — `SpaceList`、`SpaceDetail`、`AdminDashboard`、`HistoryTab`、`IQScoreTab`
- `hooks/` — `useAnalysis`、`useTheme`
- `lib/api.ts` — 所有 API 呼叫與 SSE 串流 helper
- `types/index.ts` — 後端 Pydantic model 的 TypeScript 對應

### 設計系統

- **主要強調色**：Electric Indigo（`#4F46E5`）
- **次要強調色**：Cyan（`#06B6D4`）
- **主題**：透過 `:root`／`.dark` 上的 CSS 變數提供淺色與深色模式，由 `useTheme()` hook 切換
- **字型**：Cabinet Grotesk（標題）、General Sans（內文）、JetBrains Mono（程式碼）

## GSO 套件

`packages/genie-space-optimizer/` 目錄包含獨立的 Python 套件及其前端：

- **Python 後端** — 最佳化管線、工作 notebook 與 FastAPI 服務
- **React 前端** — 使用 Bun（非 npm）建置，包含「How It Works」導覽 UI
- **部署形式** — 安裝至應用程式 Python 環境的 wheel + 用於最佳化 DAG 的 Databricks Job
- **自有檔案** — `pyproject.toml`、`uv.lock`、`package.json`、`bun.lock`

主要 Workbench 應用程式透過 `backend/routers/auto_optimize.py` proxy GSO 功能。

## 資料流程

### SSE 串流

一個端點透過 FastAPI 的 `StreamingResponse` 使用 Server-Sent Events：

| 端點 | 用途 |
|----------|-----|
| `/api/create/agent/chat` | Create Agent 事件（15 秒 keepalive） |

前端在 `lib/api.ts` 中透過手動 `fetch` + `ReadableStream`（而非 `EventSource` API）消費 SSE。緩衝區會以 `\n\n` 分隔符切分。

對 SSE 端點而言，middleware 中的 OBO `ContextVar` 在 `call_next` 後**不會**清除，因為回應本文會在 middleware 返回後以 lazy 方式串流。串流 handler 會將使用者 token 暫存於 `request.state`，並在 generator 內重新設定。

### 持久化

| 儲存體 | 技術 | 內容 |
|-------|-----------|----------|
| Lakebase | PostgreSQL（asyncpg） | `scan_results`、`starred_spaces`、`seen_spaces`、`optimization_runs`、`agent_sessions` |
| Delta Tables | Unity Catalog | GSO 最佳化狀態：`GSO_CATALOG.GSO_SCHEMA` 下的 12 個資料表 |
| MLflow | 實驗追蹤 | LLM 呼叫追蹤、基準評估與 prompt registry |

未設定 `LAKEBASE_HOST` 時，Lakebase 會妥善降級為記憶體內字典，讓應用程式在沒有資料庫時仍可運作（但不具持久性）。

## 重要設計決策

1. **沒有本機開發伺服器** — 應用程式依賴僅在 Databricks App 環境可用的 Databricks OBO 驗證、Lakebase 與 model serving 端點。所有測試都透過部署到實際工作區執行。

2. **兩種部署機制** — `deploy.sh` 管理應用程式（建立、同步、`databricks apps deploy`）；GSO 最佳化工作由 DABs 管理（`databricks bundle deploy -t app`）。兩者共存但彼此獨立。

3. **Pydantic／TypeScript model 同步** — 必須手動保持 `backend/models.py` 與 `frontend/src/types/index.ts` 同步，沒有程式碼產生步驟。

4. **根目錄 `package.json` 不執行任何操作** — 僅為滿足 Databricks Apps 平台建置 hook 而存在；實際前端建置在 `frontend/` 中執行。

## 下一步

- [驗證與權限](/docs/platform/authentication) — 雙重驗證模型的詳細說明
- [API 參考](/docs/reference/api) — 完整端點清單
