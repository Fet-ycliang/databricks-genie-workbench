# 附錄 B：疑難排解

## 常見問題

| 症狀 | 原因 | 修正 |
|---------|-------|-----|
| 應用程式顯示空白頁面 | `frontend/dist/` 缺少或過時 | Re-run `./scripts/deploy.sh --update`, or rerun `notebooks/install.py` for notebook installs |
| `Could not import module "backend.main"` | 工作區缺少原始檔 | Re-run `./scripts/deploy.sh --update` (full sync), or rerun `notebooks/install.py` |
| `No dependencies file found` | 應用程式來源缺少 `pyproject.toml`／`uv.lock` | Re-run the active deploy path and verify generated source includes `pyproject.toml` and `uv.lock` |
| "Failed to list spaces" | 未連結 Lakebase | Set `GENIE_LAKEBASE_INSTANCE` and re-run `./scripts/deploy.sh --update`, or rerun `notebooks/install.py` with Lakebase enabled |
| `Catalog 'X' is not accessible` | catalog 錯誤或缺少權限 | `databricks catalogs list --profile <profile>` |
| `Invalid SQL warehouse resource` | warehouse 不存在或沒有 CAN_USE | `databricks warehouses list --profile <profile>` |
| `Maximum number of apps` | 工作區已達 300 個應用程式上限 | 刪除未使用的應用程式 |
| Auto-Optimize fails at "Baseline Evaluation" with `FEATURE_DISABLED` | 未啟用 Prompt Registry | 聯絡工作區管理員啟用 MLflow Prompt Registry |
| Unresolved `__GSO_*__` placeholders | The active deploy path could not patch `app.yaml` | Ensure `GENIE_CATALOG` or notebook `catalog` is set; check deploy output for warnings |
| GSO job creation fails during local deploy | Bundle deploy failed (CLI version, auth, or build issue) | Check `databricks bundle deploy -t app` output; ensure CLI >= 0.297.2 |
| GSO job creation fails in notebook install | Generated GSO notebook/wheel upload or Jobs API reset failed | Review notebook status output; rerun from the top after pulling latest repo changes |
| Notebook output appears stale | Databricks notebook session cached old Python modules | Pull latest changes, rerun `notebooks/install.py` from the top, and detach/restart the compute session if output still reflects old code |
| Notebook upload fails (`RESOURCE_DOES_NOT_EXIST`) | `/Workspace/Shared/` not writable by deployer | 檢查上傳路徑的工作區層級權限 |

## 權限錯誤

| 症狀 | 原因 | 修正 |
|---------|-------|-----|
| "You need CAN_EDIT or CAN_MANAGE permission" on optimize trigger | 使用者缺少 Genie Space 權限 | 與使用者分享 Space（CAN_EDIT 或 CAN_MANAGE） |
| "The service principal does not have CAN_MANAGE" | Space 未分享給 SP | 與應用程式的 SP 分享 Space（CAN_MANAGE） |
| "OBO token lacks genie scope, retrying with service principal" (in logs) | 使用者 token 缺少 `dashboards.genie` scope | 會自動透過 SP fallback 處理——除非 SP 也失敗，否則不需動作 |
| Optimization job fails with catalog/schema access errors | SP 缺少參照資料的 UC 權限 | 對參照的 schema 將 `SELECT` 授予 SP |
| "Permission denied" on scan | 使用者缺少 Genie Space 存取權 | Share the space with the user |

## Lakebase 問題

| 症狀 | 原因 | 修正 |
|---------|-------|-----|
| "Failed to list spaces" on first load | 未連結 Lakebase | 重新執行 `deploy.sh --update` 或在啟用 Lakebase 的情況下重新執行 `notebooks/install.py` |
| Connection timeouts after ~1 hour | 憑證重新整理失敗 | 檢查記錄中的 `generate_database_credential` 錯誤 |
| Tables not created on startup | SP 缺少 CONNECT 或 CREATE ON DATABASE | Re-run `deploy.sh --update` or rerun `notebooks/install.py` to re-create the SP role and grants |
| `permission denied for sequence scan_results_id_seq` | New app is reusing a Lakebase `genie` schema owned by an older app SP | Reuse the original app instance or move the new app to a fresh Lakebase project |
| 掃描結果未持久化 | Lakebase 寫入失敗 | 檢查記錄中的 `Failed to persist scan result` |
| 重新啟動後 Agent Session 遺失 | Lakebase not configured | 沒有 Lakebase 時，Session 使用記憶體內儲存（暫時性） |

### 跨應用程式重複使用 Lakebase

正常操作中，Lakebase 持久化限定於應用程式執行個體。最初建立 `genie` schema 的應用程式 service principal 擁有其資料表與序列。若稍後將不同的 Databricks App 執行個體指向同一 Lakebase 專案，新的應用程式 service principal 可能無法寫入現有序列。

若要更新產品，請保持 `GENIE_APP_NAME` 不變並執行：

```bash
./scripts/deploy.sh --update
```

對新的應用程式執行個體，請使用新的 `GENIE_LAKEBASE_INSTANCE`。除非 Lakebase 專案擁有者或工作區管理員刻意遷移現有 `genie` schema、資料表與序列的所有權，否則跨應用程式重複使用現有 Lakebase 專案不是受支援的安裝路徑。

## GSO／Auto-Optimize 問題

| 症狀 | 原因 | 修正 |
|---------|-------|-----|
| "GSO not configured" in health check | `GSO_JOB_ID` or `GSO_CATALOG` not set | Re-run the active deploy path so `app.yaml` is patched with GSO values |
| Optimization job never starts | 工作不存在或 SP 無法執行 | 確認工作存在於工作區；驗證 SP 具備工作上的 CAN_MANAGE |
| Job stuck in QUEUED | 沒有可用的 cluster 或 warehouse | 檢查 cluster 原則與 warehouse 可用性 |
| "Baseline Evaluation" fails | 基準問題參照無法存取的資料表 | 對所有參照的 schema 將 SP `SELECT` 授予 |
| "FEATURE_DISABLED" during preflight | MLflow 未啟用 Prompt Registry | Contact workspace admin to enable it |
| Patches generated but accuracy doesn't improve | 最佳化策略已耗盡 | 執行可能進入 `STALLED` 狀態——檢閱建議以手動改善 |
| `__GSO_*__` values in running app | The active deploy path did not patch `app.yaml` before deploy | Check `GENIE_CATALOG` in `.env.deploy` or notebook `catalog`; re-run deploy |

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

> `MLFLOW_EXPERIMENT_ID` 是工作區專屬值。應用程式會在啟動時驗證，若實驗不存在則以無訊息方式停用追蹤。若要啟用追蹤，請建立 MLflow 實驗，並在部署前更新 `app.yaml` 中的值。

## 相關文件

- [部署指南](../08-deployment-guide.md) — 部署命令與設定
- [操作指南](../09-operations-guide.md) — 監控與管理
- [驗證與權限](../03-authentication-and-permissions.md) — 權限模型
- [環境變數](C-environment-variables.md) — 完整變數參考
