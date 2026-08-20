---
sidebar_position: 2
description: "app.yaml 與 .env.deploy 變數的完整參考。"
---

# 環境變數

## 應用程式環境變數（`app.yaml`）

這些變數定義於 `app.yaml`，並注入應用程式執行階段。placeholder 值（例如 `__GSO_CATALOG__`）會在部署前由 `deploy.sh` 修補。

### MLflow 追蹤

| 變數 | 值 | 說明 |
|----------|-------|-------------|
| `MLFLOW_TRACKING_URI` | `databricks` | MLflow tracking server（Databricks 工作區） |
| `MLFLOW_REGISTRY_URI` | `databricks-uc` | MLflow model registry（Unity Catalog） |
| `MLFLOW_EXPERIMENT_ID` | `__MLFLOW_EXPERIMENT_ID__` | 追蹤 LLM 呼叫的實驗。工作區專屬；於啟動時驗證，無效時清除 |

### LLM 模型

| 變數 | 值 | 說明 |
|----------|-------|-------------|
| `LLM_MODEL` | `__LLM_MODEL__` | 用於分析與 Create Agent 的 Databricks model serving 端點。預設：`databricks-claude-sonnet-4-6` |

### SQL Warehouse

| 變數 | 來源 | 說明 |
|----------|--------|-------------|
| `SQL_WAREHOUSE_ID` | `valueFrom: sql-warehouse` | SQL Warehouse ID，從名為 `sql-warehouse` 的應用程式資源取得 |

### Genie Agent 設定

| 變數 | 值 | 說明 |
|----------|-------|-------------|
| `GENIE_TARGET_DIRECTORY` | `/Shared/` | 新 Genie Agent 的建立位置；需要時可覆寫為特定資料夾 |

### 本機開發

| 變數 | 值 | 說明 |
|----------|-------|-------------|
| `DEV_USER_EMAIL` |（空白）| 本機開發驗證的使用者電子郵件。僅在 Databricks Apps 外執行時使用 |

### Lakebase PostgreSQL

| 變數 | 來源 | 說明 |
|----------|--------|-------------|
| `LAKEBASE_HOST` | `valueFrom: postgres` | 主機名稱，從 `postgres` 應用程式資源注入 |
| `LAKEBASE_PORT` | `5432` | PostgreSQL 連接埠 |
| `LAKEBASE_DATABASE` | `databricks_postgres` | 資料庫名稱（Lakebase 標準預設值） |
| `LAKEBASE_INSTANCE_NAME` | `__LAKEBASE_INSTANCE__` | Lakebase Autoscaling 專案名稱（由部署指令碼修補） |

### Auto-Optimize（GSO 引擎）

| 變數 | 來源 | 說明 |
|----------|--------|-------------|
| `GSO_CATALOG` | `__GSO_CATALOG__` | 最佳化器狀態資料表使用的 Unity Catalog。從 `.env.deploy` 修補 |
| `GSO_SCHEMA` | `genie_space_optimizer` | catalog 內的 GSO 資料表 schema（固定名稱） |
| `GSO_JOB_ID` | `__GSO_JOB_ID__` | 最佳化 DAG 的 Databricks Job ID。從 bundle 部署狀態修補 |
| `GSO_WAREHOUSE_ID` | `valueFrom: sql-warehouse` | GSO 查詢使用的 SQL Warehouse |

## 部署設定變數（`.env.deploy`）

這些變數會在部署時由 `deploy.sh` 與 `install.sh` 使用。它們**不會**直接注入應用程式執行階段——部署指令碼會使用它們修補 `app.yaml` placeholder 並設定資源。

| 變數 | 必要 | 預設值 | 說明 |
|----------|----------|---------|-------------|
| `GENIE_WAREHOUSE_ID` | 是 | — | SQL Warehouse ID（warehouse URL 或詳細資料頁中的十六進位字串） |
| `GENIE_CATALOG` | 是 | — | Unity Catalog 名稱（需要 CREATE SCHEMA 權限） |
| `GENIE_APP_NAME` | 否 | `genie-workbench` | Databricks App 名稱（在工作區中必須唯一） |
| `GENIE_DEPLOY_PROFILE` | 否 | `DEFAULT` | Databricks CLI profile 名稱 |
| `GENIE_LLM_MODEL` | 否 | `databricks-claude-sonnet-4-6` | 分析使用的 LLM serving 端點 |
| `GENIE_LAKEBASE_INSTANCE` | 否 | `<app-name>` | Lakebase Autoscaling 專案名稱（由部署自動佈建） |

## 變數流程

```mermaid
flowchart LR
    env[".env.deploy<br/>GENIE_CATALOG · GENIE_WAREHOUSE_ID · ..."] -->|"deploy.sh patches placeholders"| tmpl["app.yaml (template)<br/>__GSO_CATALOG__ · __LLM_MODEL__"]
    tmpl --> deployed["app.yaml (deployed)<br/>real values"]
    deployed --> runtime["App Runtime<br/>env vars injected"]
```

1. `install.sh` 收集值並寫入 `.env.deploy`
2. `deploy.sh` 讀取 `.env.deploy`，並修補 `app.yaml` 中的 `__PLACEHOLDER__` 字串
3. `databricks apps deploy` 上傳修補後的 `app.yaml`
4. Databricks Apps 平台將環境變數注入執行中的容器
5. `valueFrom` 變數（例如 `LAKEBASE_HOST`、`SQL_WAREHOUSE_ID`）會在執行階段從應用程式資源解析

## 相關文件

- [部署指南](/docs/getting-started/deployment-guide) — 部署工作流程與設定
- [操作指南](/docs/platform/operations) — MLflow 與 Lakebase 管理
