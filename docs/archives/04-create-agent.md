# 建立 Agent

Create Agent 是多回合、可呼叫工具的 LLM Agent，會引導使用者從商務需求建立完整設定並部署 Genie Space。它透過對話介面處理資料探索、剖析、計畫產生、設定組合、驗證與 Space 建立。

## 運作方式

Agent 會依六個步驟按結構推進；每個步驟先收集特定資訊，再進入下一步：

```
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│ Requirements │───▶│ Data Sources │───▶│  Inspection  │
│ What does    │    │ Which tables │    │ Profile cols │
│ the space    │    │ and schemas? │    │ assess data  │
│ need to do?  │    │              │    │ quality      │
└──────────────┘    └──────────────┘    └──────────────┘
                                               │
       ┌───────────────────────────────────────┘
       ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│     Plan     │───▶│ Config Create│───▶│Post-Creation │
│ Generate and │    │ Build, valid-│    │ Summary and  │
│ present the  │    │ ate, deploy  │    │ next steps   │
│ space plan   │    │ the space    │    │              │
└──────────────┘    └──────────────┘    └──────────────┘
```

### 步驟說明

| 步驟 | 標籤 | 執行內容 |
|------|-------|-------------|
| `requirements` | 了解需求 | Agent 收集商務情境、使用案例、術語與目標讀者 |
| `data_sources` | 探索資料 | Agent 瀏覽 Unity Catalog（catalog → schema → table）尋找相關資料表 |
| `inspection` | 檢查資料表 | Agent 剖析欄位、評估資料品質並檢查資料表使用模式 |
| `plan` | 建立計畫 | Agent 產生包含資料表、問題、範例 SQL 與基準的結構化計畫 |
| `config_create` | 建立 Space | Agent 建立 `serialized_space` 設定、驗證設定並建立 Genie Space |
| `post_creation` | 完成 | Agent 提供摘要與 Space URL，並建議下一步（例如執行 IQ Scan） |

步驟偵測會自動執行——Agent 使用 `backend/prompts_create/` 中的 `detect_step()`，從對話歷程推斷目前步驟。

## 工具清單

Agent 可使用分為六個類別的 17 個工具：

### UC 探索

| 工具 | 用途 |
|------|---------|
| `discover_catalogs` | 列出使用者可存取的 Unity Catalog catalog |
| `discover_schemas` | 列出 catalog 內的 schema |
| `discover_tables` | 列出 catalog.schema 內的資料表 |
| `describe_table` | 取得完整資料表中繼資料（欄位、類型、註解） |

### 剖析與品質

| 工具 | 用途 |
|------|---------|
| `profile_columns` | 統計剖析：相異值數量、null、最小／最大值與範例值 |
| `assess_data_quality` | 資料品質評估：完整性、一致性與異常 |
| `profile_table_usage` | 使用模式：查詢頻率與存取模式 |

### SQL

| 工具 | 用途 |
|------|---------|
| `test_sql` | 在 warehouse 上執行 SQL 查詢（最多同時 8 個） |
| `discover_warehouses` | 列出可用的 SQL warehouse |

### Schema 與設定

| 工具 | 用途 |
|------|---------|
| `get_config_schema` | 傳回 Genie Space JSON schema 參考 |
| `generate_config` | 從計畫建立 `serialized_space` 設定 |
| `validate_config` | 根據 Genie API schema 驗證設定（錯誤 + 警告） |
| `update_config` | 修改現有 Space 的設定 |

### 計畫

| 工具 | 用途 |
|------|---------|
| `generate_plan` | 產生結構化計畫（委派給平行計畫建置器） |
| `present_plan` | 將計畫呈現給使用者以供檢閱／編輯 |

### 部署

| 工具 | 用途 |
|------|---------|
| `create_space` | 透過 Databricks API 建立新的 Genie Space |
| `update_space` | 更新現有 Genie Space |

## 平行計畫產生

當 Agent 呼叫 `generate_plan` 時，要求會路由至 `backend/services/plan_builder.py`，並將工作拆成五個平行區段：

| 區段 | 產生的內容 |
|---------|-------------------|
| `tables` | 資料表選取、描述與欄位設定 |
| `questions` | Space 的範例問題 |
| `example_sqls` | 含使用指引的問題－SQL 範例配對 |
| `benchmarks` | 用於準確度量測的基準問答配對 |
| `analytics` | Join 規格、measure、filter 與運算式 |

這些區段會使用含 3 個 worker 的 `ThreadPoolExecutor` 同時產生。所有區段完成後，`_assemble()` 會合併結果，而 `_validate_plan_sqls()` 會以 8 個並行檢查執行 SQL 驗證，以捕捉語法錯誤。

## 模型選取

Create Agent 可使用 `GET /api/models` 傳回的精選 Databricks 託管 FMAPI chat 端點。要求省略 `model` 時，只要工作區的 `LLM_MODEL` 位於精選相容性清單中，就會維持為預設值。

精選清單只包含與目前 Chat Completions 工具呼叫迴圈相容的模型。在 Create Agent 移至 Responses API 前，會刻意排除 GPT 5.5 端點，因為它們在 `/v1/chat/completions` 上拒絕帶有 reasoning effort 的 function tools。

SSE 串流作用中時，UI 會停用模型切換。回合間的變更會儲存至 `CreateAgentSession`，並套用至下一個非延續要求；自動延續回合會保留 Session 目前模型，避免單一邏輯回合混用模型。

選取的模型會與 Session 一起持久化在 Lakebase，並用於串流 Agent 呼叫、設定修復與平行計畫產生。

## 快速路徑

使用者在 UI 檢閱計畫並按一下「Create」（以 `edited_plan` 傳送 `action: "create"`）時，Agent 會使用 `_fast_create` 略過額外的 LLM 回合，直接：

1. 呼叫 `generate_config`，從計畫建立 `serialized_space`
2. 呼叫 `validate_config` 檢查錯誤
3. 呼叫 `create_space`（若修改現有 Space 則呼叫 `update_space`）

這可避免不必要的 LLM 推論，並在數秒內完成。

## 自動串接

在某些工具呼叫後，Agent 會自動串接至下一個邏輯步驟，不需再進行 LLM 回合：

- `generate_config` 後 → 自動呼叫 `validate_config`
- `validate_config`（若無錯誤）後 → 自動呼叫 `create_space` 或 `update_space`

這可降低延遲並維持流程順暢。

## 串流通訊協定

Create Agent 使用 SSE（Server-Sent Events）將進度串流至前端。每個事件都是含有 `type` 欄位的 JSON 物件：

| 事件類型 | 用途 |
|------------|---------|
| `session` | 用於重新連線的 Session ID |
| `step` | 目前步驟標籤與思考狀態 |
| `thinking` | Agent 正在處理（顯示思考指示器） |
| `tool_call` | Agent 正在呼叫工具（名稱 + 引數） |
| `tool_result` | 工具執行結果 |
| `message_delta` | LLM 的增量文字（逐 token 串流） |
| `message` | Agent 的完整訊息 |
| `created` | Genie Space 已建立（包含 space ID 與 URL） |
| `updated` | 現有 Space 已更新 |
| `heartbeat` | 保活 ping（每 15 秒一次，以防 proxy timeout） |
| `error` | 發生錯誤 |
| `done` | 串流完成（可能包含 `needs_continuation: true`） |

### 延續通訊協定

每個 HTTP 要求剛好執行 **一次** LLM 推論與 **一批**工具呼叫，然後關閉。如此可讓每個回應維持在 Databricks Apps reverse proxy timeout（約 120 秒）之內。

當 LLM 要求工具時，`done` 事件會帶有 `needs_continuation: true`。前端會立即以空訊息開啟新的 SSE 串流，開始下一回合。在遵守 HTTP timeout 限制的同時，這能建立無縫的多回合體驗。

## Session 持久化

Agent Session 會在頁面重新整理後保留：

- **L1（記憶體內）**：為作用中的 Session 提供快速存取
- **L2（Lakebase）**：持久儲存；Session 可在應用程式重新啟動後保留

`backend/services/create_agent_session.py` 管理兩層快取。Session 會儲存完整訊息歷程與目前步驟，因此可透過 `GET /api/create/agent/sessions/{session_id}` 重新連線。

## 原始檔

- `backend/services/create_agent.py` — Agent 協調與串流
- `backend/services/create_agent_tools.py` — 全部 17 個工具定義
- `backend/services/plan_builder.py` — 平行計畫產生
- `backend/services/create_agent_session.py` — Session 持久化
- `backend/routers/create.py` — HTTP 端點
- `backend/prompts_create/` — 各步驟的 prompt 範本

## 相關文件

- [IQ Scanner](05-iq-scanner.md) — 建立 Space 後執行，以評估品質
- [架構概觀](02-architecture-overview.md) — Create Agent 在應用程式中的位置
