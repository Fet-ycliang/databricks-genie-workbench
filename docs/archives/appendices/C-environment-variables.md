# 附錄 C：環境變數

## 應用程式環境變數（`app.yaml`）

這些變數定義於 `app.yaml`，並注入應用程式執行階段。placeholder 值（例如 `__GSO_CATALOG__`）會在部署前由 `deploy.sh` 或 Databricks notebook 安裝程式修補。

### MLflow 追蹤

| 變數 | 值 | 說明 |
|----------|-------|-------------|
| `MLFLOW_TRACKING_URI` | `databricks` | MLflow tracking server（Databricks 工作區） |
| `MLFLOW_REGISTRY_URI` | `databricks-uc` | MLflow model registry（Unity Catalog） |
| `MLFLOW_EXPERIMENT_ID` | `__MLFLOW_EXPERIMENT_ID__` | 追蹤 LLM 呼叫的實驗。工作區專屬；於啟動時驗證，無效時清除 |

### LLM 模型

| 變數 | 值 | 說明 |
|----------|-------|-------------|
| `LLM_MODEL` | `__LLM_MODEL__` | LLM 功能使用的預設 Databricks model serving 端點。Create Agent Session 與 Auto-Optimize 執行可使用者從精選相容性清單選取的端點覆寫。預設： `databricks-claude-sonnet-4-6` |
| `GSO_LLM_ENDPOINT` | unset | 僅供 GSO 緊急／偵錯使用的選用覆寫。若未設定，GSO 使用 `LLM_MODEL` |

### SQL Warehouse

| 變數 | 來源 | 說明 |
|----------|--------|-------------|
| `SQL_WAREHOUSE_ID` | `valueFrom: sql-warehouse` | SQL Warehouse ID，從名為 `sql-warehouse` 的應用程式資源取得 |

### Genie Space 設定

| 變數 | 值 | 說明 |
|----------|-------|-------------|
| `GENIE_TARGET_DIRECTORY` | `/Shared/` | 新 Genie Space 的建立位置；需要時可覆寫為特定資料夾 |

### 本機開發

| 變數 | 值 | 說明 |
|----------|-------|-------------|
| `DEV_USER_EMAIL` | (empty) | 本機開發驗證的使用者電子郵件。僅在 Databricks Apps 外執行時使用 |

### Lakebase PostgreSQL

| 變數 | 來源 | 說明 |
|----------|--------|-------------|
| `LAKEBASE_HOST` | `valueFrom: postgres` | 主機名稱，從 `postgres` 應用程式資源注入 |
| `LAKEBASE_PORT` | `5432` | PostgreSQL 連接埠 |
| `LAKEBASE_DATABASE` | `databricks_postgres` | 資料庫名稱（Lakebase 標準預設值） |
| `LAKEBASE_INSTANCE_NAME` | `__LAKEBASE_INSTANCE__` | Lakebase Autoscaling 專案名稱（由部署路徑修補） |

### Auto-Optimize（GSO 引擎）

| 變數 | 來源 | 說明 |
|----------|--------|-------------|
| `GSO_CATALOG` | `__GSO_CATALOG__` | 最佳化器狀態資料表使用的 Unity Catalog。從 `.env.deploy` 或 notebook widget 修補 |
| `GSO_SCHEMA` | `genie_space_optimizer` | catalog 內的 GSO 資料表 schema（固定名稱） |
| `GSO_JOB_ID` | `__GSO_JOB_ID__` | 最佳化 DAG 的 Databricks Job ID。從 bundle 部署狀態或 notebook 建立的工作修補 |
| `GSO_WAREHOUSE_ID` | `valueFrom: sql-warehouse` | GSO 查詢使用的 SQL Warehouse |

## 部署設定變數（`.env.deploy`）

這些變數會在部署時由本機終端路徑（`install.sh` 與 `deploy.sh`）使用。它們**不會**直接注入應用程式執行階段——部署指令碼會使用它們修補 `app.yaml` placeholder 並設定資源。

Databricks notebook 路徑不會寫入 `.env.deploy`；它透過 `notebooks/install.py` widget 收集等效值。

| 變數 | 必要 | 預設值 | 說明 |
|----------|----------|---------|-------------|
| `GENIE_WAREHOUSE_ID` | Yes | — | SQL Warehouse ID（warehouse URL 或詳細資料頁中的十六進位字串） |
| `GENIE_CATALOG` | Yes | — | Unity Catalog 名稱（需要 CREATE SCHEMA 權限） |
| `GENIE_APP_NAME` | No | `genie-workbench` | Databricks App 名稱（在工作區中必須唯一） |
| `GENIE_DEPLOY_PROFILE` | No | `DEFAULT` | Databricks CLI profile 名稱 |
| `GENIE_LLM_MODEL` | No | `databricks-claude-sonnet-4-6` | 應用程式與 GSO 最佳化工作使用的預設 LLM serving 端點 |
| `GENIE_LAKEBASE_INSTANCE` | No | empty | 要使用或建立的 Lakebase Autoscaling 專案；安裝程式將新安裝預設為 `<app-name>-lakebase`；同一應用程式保持不變，新執行個體使用新的專案 |

## 變數流程

本機終端路徑：

```text
.env.deploy -> app.yaml template -> patched app.yaml -> databricks apps deploy
```

1. `install.sh` 收集值並寫入 `.env.deploy`
2. `deploy.sh` 讀取 `.env.deploy` 並修補 `__PLACEHOLDER__` strings in `app.yaml`
3. `databricks apps deploy` 部署修補後的來源
4. The Databricks Apps platform 將環境變數注入執行中的容器
5. `valueFrom` variables (e.g., `LAKEBASE_HOST`, `SQL_WAREHOUSE_ID`) 會在執行階段從應用程式資源解析

Databricks notebook 路徑：

```text
notebook widgets -> app.yaml template -> generated workspace source/app.yaml -> Apps API deploy
```

1. `notebooks/install.py` 讀取 widget 值並建立 `InstallConfig`
2. Notebook 在下列位置產生乾淨來源資料夾： `/Workspace/Users/<you>/.genie-workbench-deploy/<app-name>/app`
3. Notebook 僅將修補後的 `app.yaml` 寫入產生的來源資料夾
4. 已簽入的 `app.yaml` 維持為範本
5. The Databricks Apps platform 在執行階段注入環境變數並解析 `valueFrom` 資源

## 相關文件

- [部署指南](../08-deployment-guide.md) — 部署工作流程與設定
- [操作指南](../09-operations-guide.md) — MLflow 與 Lakebase 管理
