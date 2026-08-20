# Genie Space 最佳化器——流程設計文件

## 概覽

Genie Space 最佳化器（GSO）是以基準為驅動、以證據為根據的 Databricks Genie
Space 改善迴圈。它將 Genie Space 視為**受測系統**：以基準進行測量，診斷
特定問題失敗的原因，套用有界的介入措施，以相同基準重新評估，並只保留
能以明確證據改善分數的變更。

> **核心原則**
> 最佳化器不猜測，而是執行實驗。每項接受的變更都必須由修補後的證據
> 證明合理；每項拒絕的變更都會回滾。

本文件集從兩個互補的角度說明最佳化器：

1. **流程視角**——在正式環境執行的六任務 DAG：Preflight → Baseline →
   Enrichment → Lever Loop → Finalize → Deploy。
2. **科學視角**——最佳化器反覆、經裁判評估且可重現地改善的思維方式，
   並以 MLflow 作為證據層。

## 文件索引

| # | 文件 | 說明 |
|---|----------|-------------|
| 01 | [最佳化器心智模型](01-optimizer-mental-model.md) | 為什麼最佳化器是科學實驗，而不是調整提示詞的工具 |
| 02 | [六任務 DAG](02-six-task-dag.md) | Databricks Job 管道：Preflight → Baseline → Enrichment → Lever Loop → Finalize → Deploy |
| 03 | [Preflight、Benchmark、Enrichment](03-preflight-benchmark-enrichment.md) | 原始 Genie Space 如何成為可測量的實驗系統 |
| 04 | [Lever Loop 與 RCA 流程主幹](04-lever-loop-rca-process-spine.md) | 驅動每次改善嘗試的 11 階段迭代軌跡 |
| 05 | [六個最佳化槓桿](05-six-optimization-levers.md) | Tables、Metric Views、TVFs、Joins、Instructions、SQL Expressions——各槓桿會改變什麼 |
| 06 | [Finalize、Repeatability、Deploy](06-finalize-repeatability-deploy.md) | 保留集檢查、可重現性通過，以及跨工作區提升 |
| 07 | [MLflow 可觀測性與裁判](07-mlflow-observability-and-judges.md) | 證據室：實驗、資料集、追蹤、裁判、成果與快照 |
| 08 | [投影片大綱（SA 深入探討）](08-slide-outline.md) | 附視覺生成提示的 20 張投影片故事板 |

## 互動視覺化

| 檔案 | 說明 |
|------|-------------|
| [interactive-optimizer-visualization.html](interactive-optimizer-visualization.html) | 可獨立運作的互動微型網站——可在任何瀏覽器中開啟 |

## 附錄

| # | 文件 | 說明 |
|---|----------|-------------|
| A | [程式碼地圖](appendices/A-code-map.md) | 本文件集每個概念的來源檔案 |
| B | [視覺提示](appendices/B-visual-prompts.md) | 可供設計師與 LLM 影像工具重複使用的視覺描述 |
| C | [參考資料](appendices/C-references.md) | 內部文件、程式碼錨點、MLflow 與 Databricks 參考資料 |

## 一張圖看懂最佳化器

```mermaid
flowchart LR
    A[Genie Space<br/>(unmeasured)] --> B[Preflight]
    B --> C[Baseline]
    C --> D[Enrichment]
    D --> E[Lever Loop<br/>(RCA-driven)]
    E --> F[Finalize<br/>(repeatability + held-out)]
    F --> G[Deploy<br/>(approved promotion)]
    G --> H[Genie Space<br/>(measurably better)]

    classDef start fill:#1e293b,stroke:#475569,color:#e2e8f0
    classDef stage fill:#0f172a,stroke:#06b6d4,color:#e2e8f0
    classDef end fill:#064e3b,stroke:#10b981,color:#ecfdf5
    class A start
    class B,C,D,E,F,G stage
    class H end
```

## 快速閱讀路徑

| 你是…… | 從這裡開始 | 接著閱讀 |
|---|---|---|
| **準備客戶提案的 SA** | [01 心智模型](01-optimizer-mental-model.md) | [08 投影片大綱](08-slide-outline.md)、[互動 HTML](interactive-optimizer-visualization.html) |
| **正在加入 GSO 的工程師** | [02 六任務 DAG](02-six-task-dag.md) | [04 Lever Loop](04-lever-loop-rca-process-spine.md)、[附錄 A](appendices/A-code-map.md) |
| **正在除錯執行作業的操作員** | [04 流程主幹](04-lever-loop-rca-process-spine.md) | [07 MLflow 證據](07-mlflow-observability-and-judges.md) |
| **向他人解釋科學方法的 PM／主管** | [01 心智模型](01-optimizer-mental-model.md) | [07 MLflow 證據](07-mlflow-observability-and-judges.md)、[06 Finalize／Deploy](06-finalize-repeatability-deploy.md) |
| **製作視覺素材的設計師** | [附錄 B 視覺提示](appendices/B-visual-prompts.md) | [08 投影片大綱](08-slide-outline.md) |

## 五字故事

> **測量。診斷。介入。證明。學習。**

本文件集中的每個概念，都是對這五個詞的深化。

## 展示的最佳實務

| # | 最佳實務 | 實作方式 | 文件 |
|---|---------------|----------------|----------|
| 1 | 將 AI 品質視為可測量的 | 使用裁判與追蹤進行基準測試 | [01](01-optimizer-mental-model.md)、[07](07-mlflow-observability-and-judges.md) |
| 2 | 保留泛化資料集 | `train` 與 `held_out` 分割、Finalize 評估 | [03](03-preflight-benchmark-enrichment.md)、[06](06-finalize-repeatability-deploy.md) |
| 3 | 讓每個修補程式都成為假設 | RCA 證據 → 行動群組 → 提案 | [04](04-lever-loop-rca-process-spine.md) |
| 4 | 拒絕無法通過裁判的改善 | 具增益下限的 `decide_acceptance` | [04](04-lever-loop-rca-process-spine.md) |
| 5 | 讓系統版本化，而不只是模型 | 每次迭代記錄的 LoggedModel 快照 | [07](07-mlflow-observability-and-judges.md) |
| 6 | 只提升已證明的設定 | 跨環境部署 UC 註冊模型 | [06](06-finalize-repeatability-deploy.md) |
| 7 | 讓追蹤成為稽核軌跡 | `operator_transcript.md`、決策記錄、Phase H 套件 | [04](04-lever-loop-rca-process-spine.md)、[07](07-mlflow-observability-and-judges.md) |

## 關鍵統計

| 指標 | 值 |
|--------|-------|
| Job 任務（Databricks DAG） | 6（preflight、baseline、enrichment、lever_loop、finalize、deploy） |
| 流程主幹階段（每次迭代） | 11 |
| 最佳化槓桿（可選） | 6（另有始終啟用的 Lever 0 Proactive Enrichment） |
| 預設面板中的 LLM 裁判 | 6 |
| 預設面板中的 CODE 裁判 | 3 |
| Finalize 中的可重現性通過 | 3（預設） |
| 本文件集的文件數 | 8 + 3 個附錄 + 1 個互動 HTML |

## 相關文件

- 儲存庫根目錄的 [docs/archives/07-auto-optimize.md](../../../../docs/archives/07-auto-optimize.md)——操作員層級概覽
- 套件 [AGENTS.md](../../AGENTS.md)——工程不變量（Bug #1–#4）
- [packages/genie-space-optimizer/docs/](..) 中的計畫封存——歷史計畫與執行後檢討
