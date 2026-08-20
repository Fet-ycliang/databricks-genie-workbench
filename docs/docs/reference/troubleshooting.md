---
sidebar_position: 3
description: "常見問題、原因與修正方式。"
---

# 疑難排解

## 常見問題

| 症狀 | 原因 | 修正 |
|---------|-------|-----|
| 應用程式顯示空白頁面 | 缺少 `frontend/dist/`（已被 gitignore，未同步） | 重新執行 `./scripts/deploy.sh --update` |
| `Could not import module "backend.main"` | 工作區缺少原始檔 | 重新執行 `./scripts/deploy.sh --update`（完整同步） |
| `No dependencies file found` | 工作區沒有 `requirements.txt` | 重新執行 `./scripts/deploy.sh --update` |
| 「Failed to list spaces」 | 未連結 Lakebase | 在 Apps UI 連結 `postgres` 資源 |
| `Catalog 'X' is not accessible` | catalog 錯誤或缺少權限 | `databricks catalogs list --profile <profile>` |
| `Invalid SQL warehouse resource` | warehouse 不存在或沒有 CAN_USE | `databricks warehouses list --profile <profile>` |
| `Maximum number of apps` | 工作區已達 300 個應用程式上限 | 刪除未使用的應用程式 |
| Auto-Optimize 在「Baseline Evaluation」以 `FEATURE_DISABLED` 失敗 | 未啟用 Prompt Registry | 聯絡工作區管理員啟用 MLflow Prompt Registry |
| 未解析的 `__GSO_*__` placeholder | `deploy.sh` 無法修補 `app.yaml` | 確認已設定 `GENIE_CATALOG`；檢查部署輸出的警告 |
| 部署期間建立 GSO 工作失敗 | Bundle 部署失敗（CLI 版本、驗證或建置問題） | 檢查 `databricks bundle deploy -t app` 輸出；確保 CLI >= 0.297.2 且執行 `pip install build` |
| Notebook 上傳失敗（`RESOURCE_DOES_NOT_EXIST`） | 部署者無法寫入 `/Workspace/Shared/` | 檢查上傳路徑的工作區層級權限 |

## 權限錯誤

| 症狀 | 原因 | 修正 |
|---------|-------|-----|
| 觸發最佳化時顯示「You need CAN_EDIT or CAN_MANAGE permission」 | 使用者缺少 Genie Agent 權限 | 與使用者分享 Agent（CAN_EDIT 或 CAN_MANAGE） |
| 「The service principal does not have CAN_MANAGE」 | Genie Agent 未分享給 SP | 與應用程式的 SP 分享 Agent（CAN_MANAGE） |
| （記錄中）「OBO token lacks genie scope, retrying with service principal」 | 使用者 token 缺少 `dashboards.genie` scope | 會自動透過 SP fallback 處理——除非 SP 也失敗，否則不需動作 |
| 最佳化工作因 catalog／schema 存取錯誤失敗 | SP 缺少參照資料的 UC 權限 | 對參照的 schema 將 `SELECT` 授予 SP |
| 掃描顯示「Permission denied」 | 使用者缺少 Genie Agent 存取權 | 與使用者分享 Agent |

## Lakebase 問題

| 症狀 | 原因 | 修正 |
|---------|-------|-----|
| 第一次載入顯示「Failed to list spaces」 | 未連結 Lakebase | 重新執行 `deploy.sh --update` 自動連結 postgres 資源 |
| 約 1 小時後連線逾時 | 憑證重新整理失敗 | 檢查記錄中的 `generate_database_credential` 錯誤 |
| 啟動時未建立資料表 | SP 缺少 CONNECT 或 CREATE ON DATABASE | 重新執行 `deploy.sh --update` 以重新建立 SP role 與 grants |
| 掃描結果未持久化 | Lakebase 寫入失敗 | 檢查記錄中的 `Failed to persist scan result` |
| 重新啟動後 Agent Session 遺失 | 未設定 Lakebase | 沒有 Lakebase 時，Session 使用記憶體內儲存（暫時性） |

## GSO／Auto-Optimize 問題

| 症狀 | 原因 | 修正 |
|---------|-------|-----|
| 健康狀態檢查顯示「GSO not configured」 | 未設定 `GSO_JOB_ID` 或 `GSO_CATALOG` | 重新執行 `./scripts/deploy.sh`（以 bundle state 的值修補 `app.yaml`） |
| 最佳化工作永遠不啟動 | 工作不存在或 SP 無法執行 | 確認工作存在於工作區；驗證 SP 具備工作上的 CAN_MANAGE |
| 工作卡在 QUEUED | 沒有可用的 cluster 或 warehouse | 檢查 cluster 原則與 warehouse 可用性 |
| 「Baseline Evaluation」失敗 | 基準問題參照無法存取的資料表 | 對所有參照的 schema 將 `SELECT` 授予 SP |
| Preflight 期間出現「FEATURE_DISABLED」 | 未啟用 MLflow Prompt Registry | 聯絡工作區管理員啟用它 |
| 已產生修補程式但準確度沒有提升 | 最佳化策略已耗盡 | 執行可能進入 `STALLED` 狀態——檢閱建議以手動改善 |
| 執行中的應用程式出現 `__GSO_*__` 值 | `deploy.sh` 在部署前未修補 `app.yaml` | 檢查 `.env.deploy` 中的 `GENIE_CATALOG`；重新執行部署 |

## 偵錯命令

```bash
# View app logs
databricks apps logs <app-name> --profile <profile>

# Check app status
databricks apps get <app-name> --profile <profile>

# List workspace files to verify sync
databricks workspace list /Workspace/Users/<email>/<app-name>/backend --profile <profile>

# Check GSO job status
databricks jobs get <job-id> --profile <profile>

# List GSO job runs
databricks jobs list-runs --job-id <job-id> --profile <profile>

# Check SP identity
databricks apps get <app-name> --profile <profile> | grep service_principal
```

## MLflow 追蹤

:::note
`MLFLOW_EXPERIMENT_ID` 是工作區專屬值。應用程式會在啟動時驗證，若實驗不存在則以無訊息方式停用追蹤。若要啟用追蹤，請建立 MLflow 實驗，並在部署前更新 `app.yaml` 中的值。
:::

## 相關文件

- [部署指南](/docs/getting-started/deployment-guide) — 部署命令與設定
- [操作指南](/docs/platform/operations) — 監控與管理
- [驗證與權限](/docs/platform/authentication) — 權限模型
- [環境變數](/docs/reference/environment-variables) — 完整變數參考
