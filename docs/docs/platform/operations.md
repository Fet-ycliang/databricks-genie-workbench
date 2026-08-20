---
sidebar_position: 2
description: "已部署執行個體的 Lakebase、MLflow、監控與 GSO 工作管理。"
---

# 操作指南

本指南涵蓋已部署 Genie Workbench 執行個體的日常操作：Lakebase 管理、MLflow 設定、監控與 GSO 工作管理。

## Lakebase

### Schema 與資料表

應用程式第一次啟動時會建立 `genie` schema 與所有資料表（SP 擁有它建立的一切）。資料儲存在 `databricks_postgres` 資料庫：

| 資料表 | 用途 |
|-------|---------|
| `scan_results` | IQ 掃描歷史：分數、成熟度、檢查、結果與時間戳 |
| `starred_spaces` | 使用者加星號的 Agent，供快速存取 |
| `seen_spaces` | 追蹤使用者造訪過的 Agent |
| `optimization_runs` | 舊版最佳化準確度記錄（由掃描器檢查 11–12 使用） |
| `agent_sessions` | Create Agent Session 持久化（訊息歷程、步驟狀態） |

### 憑證重新整理

Lakebase 憑證會透過 Databricks SDK 自動產生（autoscaling 使用 `postgres.generate_database_credential`，provisioned 使用 `database.generate_database_credential`）。這些 OAuth token 約 1 小時後到期，因此應用程式每 **50 分鐘**重新建立 asyncpg connection pool，以提前避開到期。

### 妥善降級

若未設定 `LAKEBASE_HOST`（未連結 Lakebase），應用程式會 fallback 至**記憶體內字典**。應用程式仍可完整運作，但：

- 重新啟動後掃描結果會遺失
- 重新啟動後加星號的 Genie Agent 會遺失
- 重新啟動後 Agent Session 會遺失
- Admin Dashboard 不會顯示歷史資料

### Lakebase 疑難排解

| 症狀 | 原因 | 修正 |
|---------|-------|-----|
| 「Failed to list spaces」 | 未連結 Lakebase | 重新執行 `deploy.sh --update` 自動連結 postgres 資源 |
| 約 1 小時後發生連線錯誤 | Token 重新整理失敗 | 檢查應用程式記錄中的憑證產生錯誤 |
| 未建立資料表 | SP 缺少 CONNECT 或 CREATE ON DATABASE | 重新執行 `deploy.sh --update` 重新建立 SP role 與 grants |

## MLflow

### 實驗追蹤

Create Agent 與最佳化管線中的 LLM 呼叫會透過 MLflow 追蹤。追蹤為**選用功能**——由 `app.yaml` 中的 `MLFLOW_EXPERIMENT_ID` 環境變數控制。

啟動時，應用程式會驗證工作區中是否存在該實驗 ID。若不存在，會以無訊息方式停用追蹤（清除該變數）。

### Prompt Registry

Auto-Optimize 需要 MLflow Prompt Registry 來管理版本化的評判器 prompt。若工作區未啟用 Prompt Registry，最佳化 Preflight 工作會以 `FEATURE_DISABLED` 失敗。

### 設定

```yaml
# In app.yaml
- name: MLFLOW_TRACKING_URI
  value: "databricks"
- name: MLFLOW_REGISTRY_URI
  value: "databricks-uc"
- name: MLFLOW_EXPERIMENT_ID
  value: "<your-experiment-id>"
```

實驗 ID 是工作區專屬值。安裝程式可在設定期間建立實驗，或你也可以手動建立並更新 `app.yaml`。

## 監控

### 應用程式記錄

```bash
databricks apps logs <app-name> --profile <profile>
```

### 應用程式狀態

```bash
databricks apps get <app-name> --profile <profile>
```

### 驗證工作區檔案

```bash
databricks workspace list /Workspace/Users/<email>/<app-name>/backend --profile <profile>
```

### 重要記錄模式

| 記錄模式 | 意義 |
|-------------|---------|
| `OBO: using user token for /api/...` | 要求透過使用者 OBO token 驗證 |
| `OBO: no x-forwarded-access-token, using SP` | 沒有使用者 token——使用 SP（健康狀態檢查的預期行為） |
| `OBO token lacks genie scope, retrying with service principal` | 觸發 Genie API scope fallback |
| `Lakebase pool created` | 已建立資料庫連線 |
| `Lakebase pool re-created (credential refresh)` | 已排程的 50 分鐘 token 重新整理 |
| `Failed to persist scan result` | Lakebase 寫入失敗（檢查連線） |

## GSO 工作管理

### 建立工作

最佳化工作會在 `deploy.sh` 期間透過 `databricks bundle deploy -t app` 自動建立。它使用限定於部署者的 Terraform state。

### 重複使用工作

若工作已存在（來自先前部署），會重複使用。若要強制重新建立：

1. 在 Databricks UI 中刪除工作
2. 重新執行 `./scripts/deploy.sh --update`

### `ensure_job_run_as` 自我修復

應用程式啟動時，`_ensure_gso_job_run_as()` 會檢查最佳化工作的 `run_as` 是否符合目前應用程式 SP。若不符合（例如應用程式以不同 SP 重新部署），工作會自動更新。如此可在應用程式身分變更時避免手動重新設定。

### Bundle 管理

GSO 工作由 Databricks Asset Bundles（DABs）管理：

```bash
# Deploy/update the job (done automatically by deploy.sh)
databricks bundle deploy -t app --profile <profile>
```

**重要：**正式環境部署不要執行 `databricks bundle deploy -t dev`——它會建立帶有 `[dev username]` 前置字串且使用個別 Terraform state 的孤立工作。

`app` target 使用 `mode: development` 取得每個部署者的 Terraform state，並以 `presets.name_prefix: ""` 保持工作名稱乾淨。

### 部署後：Genie Agent 存取

部署後，應用程式的 SP 需要存取 Genie Agent，以使用 API fallback 與最佳化：

1. 安裝程式會授予 SP 現有 Genie Agent 的存取權
2. 對安裝後建立的 Agent，與 SP 分享 Agent（`CAN_MANAGE`）
3. 對參照的 schema 將 `SELECT` 授予 SP：

```sql
GRANT SELECT ON SCHEMA <catalog>.<schema> TO `<service-principal-name>`;
```

完整權限模型請參閱[驗證與權限](/docs/platform/authentication)。

## 相關文件

- [部署指南](/docs/getting-started/deployment-guide) — 初始設定與部署命令
- [驗證與權限](/docs/platform/authentication) — SP 權限
- [Auto-Optimize](/docs/features/auto-optimize) — GSO 工作管理的管線
- [疑難排解](/docs/reference/troubleshooting) — 常見問題
