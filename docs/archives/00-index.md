# Genie Workbench 文件

Genie Workbench 是用於建立、評分與最佳化 Databricks Genie Space 的統一開發工具。它以 Databricks App 部署（FastAPI 後端 + React/Vite 前端），並具備 On-Behalf-Of 驗證、Lakebase 持久化與基準測試驅動的最佳化管線。

## 目錄

| # | 文件 | 說明 |
|---|----------|-------------|
| 01 | [簡介](01-introduction.md) | Genie Workbench 的用途、目標對象、重要概念與功能概觀 |
| 02 | [架構概觀](02-architecture-overview.md) | 後端、前端、GSO 套件、資料流程與 SSE 串流 |
| 03 | [驗證與權限](03-authentication-and-permissions.md) | OBO 與 SP 雙重驗證模型、觸發流程與 GRANT 陳述式 |
| 04 | [建立 Agent](04-create-agent.md) | 從頭建立 Genie Space 的多回合 LLM Agent |
| 05 | [IQ Scanner](05-iq-scanner.md) | 規則式品質評分：12 項檢查、3 個成熟度層級 |
| 07 | [Auto-Optimize（GSO）](07-auto-optimize.md) | 基準測試驅動最佳化：6 階段 DAG、levers、閘門 |
| 08 | [部署指南](08-deployment-guide.md) | 本機終端安裝程式、Databricks notebook 安裝程式、Lakebase 設定與設定參考 |
| 09 | [操作指南](09-operations-guide.md) | Lakebase 管理、MLflow、監控與 GSO 工作操作 |

### 附錄

| # | 文件 | 說明 |
|---|----------|-------------|
| A | [API 參考](appendices/A-api-reference.md) | 所有 API 端點、驗證身分與用途 |
| B | [疑難排解](appendices/B-troubleshooting.md) | 常見問題、原因與修正方式 |
| C | [環境變數](appendices/C-environment-variables.md) | app.yaml、.env.deploy 與 notebook widget 變數流程的完整參考 |

## 快速參考

```bash
# Local terminal install (first time)
./scripts/install.sh

# Local terminal deploy (subsequent)
./scripts/deploy.sh

# Code-only update
./scripts/deploy.sh --update

# Tear down
./scripts/deploy.sh --destroy
```

若使用 Databricks 原生安裝路徑，請將儲存庫複製到 Databricks Git 資料夾，然後執行 `notebooks/install.py`。

## 從這裡開始

- **Genie Space 開發人員** — 先閱讀[簡介](01-introduction.md)，再閱讀[建立 Agent](04-create-agent.md) 與 [IQ Scanner](05-iq-scanner.md)
- **工作區管理員** — 先閱讀[部署指南](08-deployment-guide.md)，再閱讀[驗證與權限](03-authentication-and-permissions.md)
- **貢獻者** — 先閱讀[架構概觀](02-architecture-overview.md)，再閱讀你要修改之領域的功能文件
