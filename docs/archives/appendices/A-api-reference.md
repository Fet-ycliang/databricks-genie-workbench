# 附錄 A：API 參考

所有 API 端點都以 `/api` 為前置字串，並由 FastAPI router 提供。本參考列出每個端點的 HTTP 方法、驗證身分與用途。

**驗證身分索引：**
- **OBO** — 使用已登入使用者的 On-Behalf-Of token
- **SP** — 使用應用程式的 Service Principal
- **OBO → SP** — 先嘗試 OBO，發生 scope 錯誤時 fallback 至 SP
- **Mixed** — 操作的不同部分使用兩種身分

## Analysis Router（`/api`）

| 方法 | 路徑 | 驗證 | 用途 |
|--------|------|------|---------|
| POST | `/api/space/fetch` | OBO → SP | 依 ID 取得 serialized Genie Space |
| POST | `/api/space/parse` | None | 剖析貼上的 Genie API JSON（用戶端資料，不需驗證） |
| GET | `/api/debug/auth` | OBO | 僅供開發使用的驗證偵錯端點（在 Databricks Apps 上為 404） |
| GET | `/api/settings` | None | 唯讀應用程式設定（LLM 模型、warehouse、主機） |
| GET | `/api/models` | OBO | 列出精選的 Databricks 託管 FMAPI chat 端點供模型選取 |

## Spaces Router（`/api`）

| 方法 | 路徑 | 驗證 | 用途 |
|--------|------|------|---------|
| GET | `/api/spaces` | OBO → SP | 列出含 IQ 分數的 Genie Space，支援加星號排序與篩選 |
| GET | `/api/spaces/{space_id}` | OBO | Space 中繼資料 + 最新掃描 + 加星號狀態 |
| POST | `/api/spaces/{space_id}/scan` | OBO | 執行 IQ 掃描並將結果持久化至 Lakebase |
| GET | `/api/spaces/{space_id}/history` | OBO | Space 的掃描 + Auto-Optimize 執行歷史 |
| PUT | `/api/spaces/{space_id}/star` | OBO | 切換加星號狀態（Lakebase） |

## Admin Router（`/api/admin`）

| 方法 | 路徑 | 驗證 | 用途 |
|--------|------|------|---------|
| GET | `/api/admin/dashboard` | OBO | 組織範圍統計：Space 數量、掃描數量、平均分數與成熟度分布 |
| GET | `/api/admin/leaderboard` | OBO | 依 IQ 分數列出最高／最低 Space（`top_n` 參數） |
| GET | `/api/admin/alerts` | OBO | 成熟度為「Not Ready」的 Space（最多 20 個） |

## Auth Router（`/api/auth`）

| 方法 | 路徑 | 驗證 | 用途 |
|--------|------|------|---------|
| GET | `/api/auth/me` | OBO | 從 OBO headers、開發環境或 SDK 取得目前使用者資訊 |
| GET | `/api/auth/status` | OBO | 含 workspace client／驗證類型的輕量健康狀態檢查 |

## Create Router（`/api/create`）

| 方法 | 路徑 | 驗證 | 用途 |
|--------|------|------|---------|
| GET | `/api/create/discover/catalogs` | OBO | 列出 Unity Catalog catalog |
| GET | `/api/create/discover/schemas` | OBO | 列出 catalog 中的 schema |
| GET | `/api/create/discover/tables` | OBO | 列出 catalog.schema 中的資料表 |
| GET | `/api/create/discover/columns` | OBO | 列出資料表的欄位 |
| POST | `/api/create/validate` | OBO | 驗證 serialized space 設定（錯誤／警告） |
| POST | `/api/create` | OBO | 從精靈 payload 建立 Genie Space |
| POST | `/api/create/agent/chat` | OBO | **SSE** — Create Agent 對話流程 |
| GET | `/api/create/agent/sessions/{session_id}` | OBO | 載入 Agent Session 以重新整理／重新連線 |
| DELETE | `/api/create/agent/sessions/{session_id}` | OBO | 刪除 Agent Session |

## Auto-Optimize Router（`/api/auto-optimize`）

| 方法 | 路徑 | 驗證 | 用途 |
|--------|------|------|---------|
| GET | `/api/auto-optimize/health` | SP | GSO 健康狀態檢查：工作／warehouse 設定狀態 |
| GET | `/api/auto-optimize/permissions/{space_id}` | Mixed | 預先檢查 SP 管理 + UC 讀取 + Prompt Registry |
| POST | `/api/auto-optimize/trigger` | Mixed | 啟動 GSO 最佳化工作（驗證使用 OBO，提交工作使用 SP） |
| GET | `/api/auto-optimize/runs/{run_id}` | SP | 完整執行詳細資料：階段、步驟、levers 與連結 |
| GET | `/api/auto-optimize/runs/{run_id}/status` | SP | 輕量狀態輪詢：步驟與分數 |
| GET | `/api/auto-optimize/levers` | None | 列出最佳化 lever 定義 |
| POST | `/api/auto-optimize/runs/{run_id}/apply` | OBO | 將最佳化結果套用至 Genie Space |
| POST | `/api/auto-optimize/runs/{run_id}/discard` | Mixed | 捨棄執行／復原變更 |
| GET | `/api/auto-optimize/spaces/{space_id}/active-run` | SP | 檢查 QUEUED／IN_PROGRESS 執行 |
| GET | `/api/auto-optimize/spaces/{space_id}/runs` | SP | 列出 Space 的最佳化執行 |
| GET | `/api/auto-optimize/runs/{run_id}/iterations` | SP | 每次反覆的評估資料列 |
| GET | `/api/auto-optimize/runs/{run_id}/debug-data` | SP | Lakebase 與 Delta 資料的診斷 |
| GET | `/api/auto-optimize/runs/{run_id}/asi-results` | SP | ASI 評判器結果（需要 `iteration` 參數） |
| GET | `/api/auto-optimize/runs/{run_id}/question-results` | SP | 每個問題的結果（需要 `iteration` 參數） |
| GET | `/api/auto-optimize/runs/{run_id}/patches` | SP | 該執行的所有修補程式 |
| GET | `/api/auto-optimize/runs/{run_id}/suggestions` | SP | 該執行的 strategist 建議 |

## 靜態檔案提供（`main.py`）

| 方法 | 路徑 | 驗證 | 用途 |
|--------|------|------|---------|
| GET | `/` | None | 提供 `index.html`（React SPA） |
| GET | `/{full_path:path}` | None | 從 `frontend/dist/` 提供靜態資產，fallback 至 SPA |

## SSE 串流端點

一個端點使用 Server-Sent Events：

| 端點 | Keepalive | 事件 |
|----------|-----------|--------|
| `POST /api/create/agent/chat` | 15s | `session`, `step`, `thinking`, `tool_call`, `tool_result`, `message_delta`, `message`, `created`, `updated`, `heartbeat`, `error`, `done` |

前端在 `lib/api.ts` 中透過手動 `fetch` + `ReadableStream`（而非 `EventSource`）消費 SSE。緩衝區會以 `\n\n` 切分。

## 相關文件

- [驗證與權限](../03-authentication-and-permissions.md) — 各處使用哪個身分及原因
- [架構概觀](../02-architecture-overview.md) — router 與服務結構
