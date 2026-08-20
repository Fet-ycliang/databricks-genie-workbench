# 簡介

## Genie Workbench 是什麼？

Genie Workbench 是 Databricks Genie Space 的開發工具，提供商務使用者自然語言轉 SQL 的介面。它解決了「建立 Genie Space」與「可靠產生正確 SQL」之間的落差：大多數 Space 起步時中繼資料不完整、缺少指示且沒有基準測試，因而導致不佳的使用體驗。

Genie Workbench 提供五項能力，形成持續改善循環：

1. **建立** — AI Agent 會從商務需求出發，經過資料探索、檢查與計畫產生，建立完整設定的 Genie Space。
2. **評分** — 以規則為基礎的 IQ Scanner，透過 12 項檢查評估 Space 品質並指派成熟度層級。
3. **修正** — AI Agent 讀取掃描結果，產生目標明確的 JSON 修補程式，以修正設定缺口。
4. **最佳化** — 以基準測試驅動的管線（Auto-Optimize / GSO），量測實際準確度、診斷失敗原因，並反覆改善 Space 設定。
5. **追蹤** — 將每次掃描、最佳化執行與設定變更的歷史持久化儲存在 Lakebase。

## 目標讀者

- **Genie Space 開發人員** — 為組織建立與維護 Space
- **資料平台團隊** — 管理多個 Genie Space 的品質
- **工作區管理員** — 部署與操作 Workbench 應用程式

## 重要概念

| 術語 | 定義 |
|------|-----------|
| **Genie Space** | Databricks 資源，讓商務使用者以自然語言提出資料問題。以資料表、指示、範例 SQL 與基準測試進行設定。 |
| **`serialized_space`** | Genie Space 的 JSON 設定，透過 Genie Conversation API 存取。包含 `data_sources`、`instructions`、`config` 與 `benchmarks` 區段。 |
| **IQ Score** | 根據 12 項二元檢查產生的 0–12 分數；每項檢查評估 Space 設定品質的一個面向。 |
| **Maturity Tier** | 由 IQ Score 推導的三種標籤之一：**Not Ready**、**Ready to Optimize** 或 **Trusted**。 |
| **Finding** | IQ Scanner 識別出的特定設定缺口（例如「多資料表 Space 沒有 join 規格」），並附上建議的下一步。 |
| **Benchmark** | 用來量測 Genie 準確度的問答配對。專用評判器會比較預期 SQL 與 Genie 產生的 SQL。 |
| **Lever** | Auto-Optimize 中的最佳化策略類別。五種 lever 類型：資料表／欄位、metric view、TVF、join 規格，以及指示／範例 SQL。 |
| **Patch** | 對 `serialized_space` 設定的目標變更，以 `field_path` + `new_value` 配對表示。 |
| **OBO (On-Behalf-Of)** | 應用程式代表已登入使用者執行操作的驗證模型。請參閱[驗證與權限](03-authentication-and-permissions.md)。 |
| **SP (Service Principal)** | 應用程式自身的身分，用於背景工作與 API fallback。請參閱[驗證與權限](03-authentication-and-permissions.md)。 |
| **GSO (Genie Space Optimizer)** | 執行基準測試驅動最佳化管線的 Auto-Optimize 引擎套件。 |

## 功能工作流程

這些功能構成一個生命週期，可在任一點開始，並隨 Space 演進而重複：

```
┌──────────┐     ┌──────────┐     ┌──────────┐     ┌──────────────┐     ┌──────────┐
│  Create   │────▶│ IQ Scan  │────▶│   Fix    │────▶│ Auto-Optimize│────▶│  Track   │
│  Agent    │     │ (Score)  │     │  Agent   │     │   (GSO)      │     │ (History)│
└──────────┘     └──────────┘     └──────────┘     └──────────────┘     └──────────┘
                       ▲                                                       │
                       └───────────────────────────────────────────────────────┘
                                        continuous improvement
```

- **Create Agent** 從頭建立新 Space（或更新現有 Space）。
- **IQ Scanner** 評估 Space，產生結果與建議的下一步。
- **Auto-Optimize** 執行更深入、由基準測試驅動的管線，以提升準確度。
- **追蹤** 將所有結果持久化至 Lakebase，讓你查看一段時間內的進展。
- 循環會重複：最佳化後重新掃描，以查看更新後的分數。

## 下一步

- [架構概觀](02-architecture-overview.md) — 了解應用程式的建置方式
- [驗證與權限](03-authentication-and-permissions.md) — 了解安全性模型
- [部署指南](08-deployment-guide.md) — 將應用程式部署至你的工作區
