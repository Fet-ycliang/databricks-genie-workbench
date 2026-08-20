---
sidebar_position: 1
description: "每個 API 端點的 HTTP 方法、驗證身分與用途。"
---

# API 參考

所有 API 端點都以 `/api` 為前置字串，並由 FastAPI router 提供。本參考列出每個端點的 HTTP 方法、驗證身分與用途。

**驗證身分索引：**
- **OBO** — 使用已登入使用者的 On-Behalf-Of token
- **SP** — 使用應用程式的 Service Principal
- **OBO → SP** — 先嘗試 OBO，發生 scope 錯誤時 fallback 至 SP
- **Mixed** — 操作的不同部分使用兩種身分

## Analysis Router（`/api`）

| 方法 | 路徑 | 驗證 | 用途 |
|--------|------|------|---------|
| <span className="badge badge--info">POST</span> | `/api/space/fetch` | <span className="badge badge--info">OBO → SP</span> | 依 ID 取得 serialized Genie Space |
| <span className="badge badge--info">POST</span> | `/api/space/parse` | <span className="badge badge--secondary">None</span> | 剖析貼上的 Genie API JSON（用戶端資料，不需驗證） |
| <span className="badge badge--success">GET</span> | `/api/debug/auth` | <span className="badge badge--primary">OBO</span> | 僅供開發使用的驗證偵錯端點（在 Databricks Apps 上為 404） |
| <span className="badge badge--success">GET</span> | `/api/settings` | <span className="badge badge--secondary">None</span> | 唯讀應用程式設定（LLM 模型、warehouse、主機） |

## Spaces Router（`/api`）

| 方法 | 路徑 | 驗證 | 用途 |
|--------|------|------|---------|
| <span className="badge badge--success">GET</span> | `/api/spaces` | <span className="badge badge--info">OBO → SP</span> | 列出含 IQ 分數的 Genie Space，支援加星號排序與篩選 |
| <span className="badge badge--success">GET</span> | `/api/spaces/{space_id}` | <span className="badge badge--primary">OBO</span> | Space 中繼資料 + 最新掃描 + 加星號狀態 |
| <span className="badge badge--info">POST</span> | `/api/spaces/{space_id}/scan` | <span className="badge badge--primary">OBO</span> | 執行 IQ 掃描並將結果持久化至 Lakebase |
| <span className="badge badge--success">GET</span> | `/api/spaces/{space_id}/history` | <span className="badge badge--primary">OBO</span> | Space 的掃描 + Auto-Optimize 執行歷史 |
| <span className="badge badge--warning">PUT</span> | `/api/spaces/{space_id}/star` | <span className="badge badge--primary">OBO</span> | 切換加星號狀態（Lakebase） |

## Admin Router（`/api/admin`）

| 方法 | 路徑 | 驗證 | 用途 |
|--------|------|------|---------|
| <span className="badge badge--success">GET</span> | `/api/admin/dashboard` | <span className="badge badge--primary">OBO</span> | 組織範圍統計：Space 數量、掃描數量、平均分數與成熟度分布 |
| <span className="badge badge--success">GET</span> | `/api/admin/leaderboard` | <span className="badge badge--primary">OBO</span> | 依 IQ 分數列出最高／最低 Space（`top_n` 參數） |
| <span className="badge badge--success">GET</span> | `/api/admin/alerts` | <span className="badge badge--primary">OBO</span> | 成熟度為「Not Ready」的 Space（最多 20 個） |

## Auth Router（`/api/auth`）

| 方法 | 路徑 | 驗證 | 用途 |
|--------|------|------|---------|
| <span className="badge badge--success">GET</span> | `/api/auth/me` | <span className="badge badge--primary">OBO</span> | 從 OBO headers、開發環境或 SDK 取得目前使用者資訊 |
| <span className="badge badge--success">GET</span> | `/api/auth/status` | <span className="badge badge--primary">OBO</span> | 含 workspace client／驗證類型的輕量健康狀態檢查 |

## Create Router（`/api/create`）

| 方法 | 路徑 | 驗證 | 用途 |
|--------|------|------|---------|
| <span className="badge badge--success">GET</span> | `/api/create/discover/catalogs` | <span className="badge badge--primary">OBO</span> | 列出 Unity Catalog catalog |
| <span className="badge badge--success">GET</span> | `/api/create/discover/schemas` | <span className="badge badge--primary">OBO</span> | 列出 catalog 中的 schema |
| <span className="badge badge--success">GET</span> | `/api/create/discover/tables` | <span className="badge badge--primary">OBO</span> | 列出 catalog.schema 中的資料表 |
| <span className="badge badge--success">GET</span> | `/api/create/discover/columns` | <span className="badge badge--primary">OBO</span> | 列出資料表的欄位 |
| <span className="badge badge--info">POST</span> | `/api/create/validate` | <span className="badge badge--primary">OBO</span> | 驗證 serialized space 設定（錯誤／警告） |
| <span className="badge badge--info">POST</span> | `/api/create` | <span className="badge badge--primary">OBO</span> | 從精靈 payload 建立 Genie Space |
| <span className="badge badge--info">POST</span> | `/api/create/agent/chat` | <span className="badge badge--primary">OBO</span> | **SSE** — Create Agent 對話流程 |
| <span className="badge badge--success">GET</span> | `/api/create/agent/sessions/{session_id}` | <span className="badge badge--primary">OBO</span> | 載入 Agent Session 以重新整理／重新連線 |
| <span className="badge badge--danger">DELETE</span> | `/api/create/agent/sessions/{session_id}` | <span className="badge badge--primary">OBO</span> | 刪除 Agent Session |

## Auto-Optimize Router（`/api/auto-optimize`）

| 方法 | 路徑 | 驗證 | 用途 |
|--------|------|------|---------|
| <span className="badge badge--success">GET</span> | `/api/auto-optimize/health` | <span className="badge badge--secondary">SP</span> | GSO 健康狀態檢查：工作／warehouse 設定狀態 |
| <span className="badge badge--success">GET</span> | `/api/auto-optimize/permissions/{space_id}` | <span className="badge badge--warning">Mixed</span> | 預先檢查 SP 管理 + UC 讀取 + Prompt Registry |
| <span className="badge badge--info">POST</span> | `/api/auto-optimize/trigger` | <span className="badge badge--warning">Mixed</span> | 啟動 GSO 最佳化工作（驗證使用 OBO，提交工作使用 SP） |
| <span className="badge badge--success">GET</span> | `/api/auto-optimize/runs/{run_id}` | <span className="badge badge--secondary">SP</span> | 完整執行詳細資料：階段、步驟、levers 與連結 |
| <span className="badge badge--success">GET</span> | `/api/auto-optimize/runs/{run_id}/status` | <span className="badge badge--secondary">SP</span> | 輕量狀態輪詢：步驟與分數 |
| <span className="badge badge--success">GET</span> | `/api/auto-optimize/levers` | <span className="badge badge--secondary">None</span> | 列出最佳化 lever 定義 |
| <span className="badge badge--info">POST</span> | `/api/auto-optimize/runs/{run_id}/apply` | <span className="badge badge--primary">OBO</span> | 將最佳化結果套用至 Genie Space |
| <span className="badge badge--info">POST</span> | `/api/auto-optimize/runs/{run_id}/discard` | <span className="badge badge--warning">Mixed</span> | 捨棄執行／復原變更 |
| <span className="badge badge--success">GET</span> | `/api/auto-optimize/spaces/{space_id}/active-run` | <span className="badge badge--secondary">SP</span> | 檢查 QUEUED／IN_PROGRESS 執行 |
| <span className="badge badge--success">GET</span> | `/api/auto-optimize/spaces/{space_id}/runs` | <span className="badge badge--secondary">SP</span> | 列出 Space 的最佳化執行 |
| <span className="badge badge--success">GET</span> | `/api/auto-optimize/runs/{run_id}/iterations` | <span className="badge badge--secondary">SP</span> | 每次反覆的評估資料列 |
| <span className="badge badge--success">GET</span> | `/api/auto-optimize/runs/{run_id}/debug-data` | <span className="badge badge--secondary">SP</span> | Lakebase 與 Delta 資料的診斷 |
| <span className="badge badge--success">GET</span> | `/api/auto-optimize/runs/{run_id}/asi-results` | <span className="badge badge--secondary">SP</span> | ASI 評判器結果（需要 `iteration` 參數） |
| <span className="badge badge--success">GET</span> | `/api/auto-optimize/runs/{run_id}/question-results` | <span className="badge badge--secondary">SP</span> | 每個問題的結果（需要 `iteration` 參數） |
| <span className="badge badge--success">GET</span> | `/api/auto-optimize/runs/{run_id}/patches` | <span className="badge badge--secondary">SP</span> | 該執行的所有修補程式 |
| <span className="badge badge--success">GET</span> | `/api/auto-optimize/runs/{run_id}/suggestions` | <span className="badge badge--secondary">SP</span> | 該執行的 strategist 建議 |

## 靜態檔案提供（`main.py`）

| 方法 | 路徑 | 驗證 | 用途 |
|--------|------|------|---------|
| <span className="badge badge--success">GET</span> | `/` | <span className="badge badge--secondary">None</span> | 提供 `index.html`（React SPA） |
| <span className="badge badge--success">GET</span> | `/{full_path:path}` | <span className="badge badge--secondary">None</span> | 從 `frontend/dist/` 提供靜態資產，fallback 至 SPA |

## SSE 串流端點

一個端點使用 Server-Sent Events：

| 端點 | Keepalive | 事件 |
|----------|-----------|--------|
| `POST /api/create/agent/chat` | 15s | `session`, `step`, `thinking`, `tool_call`, `tool_result`, `message_delta`, `message`, `created`, `updated`, `heartbeat`, `error`, `done` |

前端在 `lib/api.ts` 中透過手動 `fetch` + `ReadableStream`（而非 `EventSource`）消費 SSE。緩衝區會以 `\n\n` 切分。

## 相關文件

- [驗證與權限](/docs/platform/authentication) — 各處使用哪個身分及原因
- [架構概觀](/docs/getting-started/architecture-overview) — router 與服務結構
