---
sidebar_position: 3
description: "基準測試驅動最佳化：6 項工作管線、5 個 lever、3 道閘門與 9 個評判器。"
---

# Auto-Optimize（GSO）

Auto-Optimize 是基準測試驅動的最佳化管線，會量測 Genie Agent 準確度、診斷失敗，並反覆套用中繼資料修補程式，直到達到品質門檻。它由 Genie Space Optimizer（GSO）引擎提供支援——這是位於 `packages/genie-space-optimizer/` 的獨立 Python 套件。

## 概觀

不同於[IQ Scanner](/docs/features/iq-scanner)（產生即時規則式結果），Auto-Optimize 會執行**閉迴路管線**：產生基準、使用專用評判器將 Genie 產生的 SQL 與預期答案比較、識別失敗模式、提出並測試中繼資料變更，且只提交通過多階段評估閘門的變更。

## 6 項工作管線

最佳化會以 Databricks Lakeflow Job 執行，包含六個循序工作：

```mermaid
flowchart LR
    p1["1 · Preflight"] --> p2["2 · Baseline Eval"]
    p2 --> p3["3 · Enrichment"]
    p3 --> p4["4 · Lever Loop"]
    p4 --> p5["5 · Finalize"]
    p5 --> p6["6 · Deploy"]
```

### 工作詳細資料

| # | 工作 | 用途 | 主要動作 |
|---|------|---------|-------------|
| 1 | **Preflight** | 驗證先決條件 | 檢查 SP 權限、驗證基準問題、驗證資料表存取權，確保 Prompt Registry 已啟用 |
| 2 | **Baseline Evaluation** | 量測目前準確度 | 透過 Genie 執行所有基準問題，以 9 個評判器評估並建立基準分數 |
| 3 | **Enrichment** | 收集最佳化情境 | 主動增強中繼資料——剖析資料表、分析查詢模式並識別改善機會 |
| 4 | **Lever Loop** | 反覆最佳化 | 核心迴圈：以 RCA 為依據找出失敗 → 分群 → 選一個動作群組（cluster + lever）→ 產生修補程式 → 安全閘門 → 套用 → 重新評估 → 接受或復原 |
| 5 | **Finalize** | 整合結果 | 合併已接受的修補程式、驗證最終設定並計算最終準確度 |
| 6 | **Deploy** | 套用至 Agent | 選擇性地將最佳化設定套用至即時 Genie Agent |

## Levers

Levers 是最佳化器可套用的中繼資料變更類別。**Lever 0（Proactive Enrichment）** 一律先在 Enrichment 工作執行，無法由使用者選取。**Levers 1–6** 是 lever loop 可選擇的自適應 lever，可在 Optimize 索引標籤中依執行選取。

| Lever | 名稱 | 目標 | 範例 |
|-------|------|--------|----------|
| **0** | Proactive Enrichment *（永遠啟用）* | Agent 尚未內嵌的 UC 中繼資料 | 資料表／欄位描述、詞彙表術語、UC 標籤——僅限非行為情境 |
| **1** | Tables & Columns | 資料表 allowlist + 每欄位中繼資料 | 新增資料表、新增欄位同義詞／別名、標記已淘汰欄位 |
| **2** | Metric Views | 受治理的 metric 定義 | 為常見彙總新增或改善 metric view |
| **3** | Table-Valued Functions | 參數化 SQL 模式 | 為重複的查詢形狀註冊 TVF |
| **4** | Join Specifications | 資料表關聯 | 新增或修正 join 規格／偏好的 join key |
| **5** | Genie Agent Instructions | 自然語言指引 | 在 instructions 區塊新增領域術語、路由規則或護欄 |
| **6** | SQL Expressions | 範例 SQL 程式庫 | 新增實作範例、取代過時範例 |

Lever loop 的 **strategist** 會分析目前的失敗模式，選取最可能處理問題的 lever。

## Lever Loop

Auto-Optimize 的核心是以證據為依據的反覆流程——**量測、診斷、介入、證明、學習**——絕不憑猜測變更 Genie Agent：

```mermaid
flowchart LR
    rca["Diagnose<br/>RCA-ground<br/>failing traces"] --> cl["Cluster<br/>group similar<br/>failures"]
    cl --> ag["Intervene<br/>one action group<br/>(cluster + lever)"]
    ag --> gate["Gate + Apply<br/>safety gates →<br/>patch the config"]
    gate --> ev["Prove<br/>re-evaluate on<br/>the train set"]
    ev --> acc["Accept / Rollback<br/>+ write a<br/>reflection"]
```

1. **診斷** — 對每個失敗的基準問題，最佳化器從追蹤資料建立根本原因（RCA）帳冊：Genie 撰寫的 SQL、評判器判定，以及使用的資料表／join。
2. **分群** — 將具有相同根本原因的失敗分組，讓一個修補程式可以修正整個主題。
3. **介入** — strategist 每次反覆只承諾**一個**動作群組（cluster 搭配 lever）。一次只變更一項，能清楚歸因因果關係。
4. **閘門 + 套用** — 提出的修補程式先通過下列安全閘門；倖存者套用至候選設定，並保留反覆前快照以便復原。
5. **證明** — 使用相同的評判器面板，透過套用修補的 Agent 重新評估 train benchmark。
6. **接受／學習** — 下列接受規則會保留或復原變更，並以 reflection 記錄有效作法，讓 strategist 不再重走死路。

## 接受：分數真的改善了嗎？

每次反覆都由單一明確規則（`decide_acceptance`）決定保留或捨棄：套用修補後 Agent 的 **post-arbiter 準確度**必須至少超過沿用的基準增益門檻。

```
accept if  candidate_accuracy ≥ baseline_accuracy + min_gain_pp
```

| 結果 | 條件 |
|---------|-----------|
| `ACCEPTED` | 增益 ≥ `min_gain_pp` 且沒有退步 |
| `REJECTED_INSUFFICIENT_GAIN` | 分數上升幅度低於門檻 |
| `REJECTED_REGRESSION` | 分數下降 |

增益門檻為 `MIN_POST_ARBITER_GAIN_PP`（環境變數 `GSO_MIN_POST_ARBITER_GAIN_PP`，預設 `0.0`——因此任何真正的正增益都會接受）。遭拒的修補集合會從反覆前快照**復原**，strategist 會記錄 reflection，避免重試相同方法。

## 安全閘門

提出的修補程式在套用前必須通過安全閘門管線（`GATE_PIPELINE_ORDER`）。只有倖存者會被套用與評估：

| 閘門 | 檢查內容 |
|------|----------------|
| `intra_ag_dedup` | 合併動作群組內重複的提案 |
| `lever5_structural` | 拒絕內容為空的修補提案（沒有 `patch_text`／`value`／`new_text`／`example_sql`） |
| `rca_groundedness` | 修補程式必須帶有 `rca_id`，連結至分群 RCA 結果——不可猜測 |
| `blast_radius` | 限制單一修補程式可觸及的不同資料表數量（預設 5） |
| `content_fingerprint_dedup` | 捨棄內容 fingerprint 已復原過的修補程式 |
| `dead_on_arrival` | 捨棄 no-op 修補程式（不會變更設定），並記錄其 signature |

:::note
`slice`、`p0`、`full`、`held_out` 與 `enrichment` 是評估**範圍**而非閘門。舊版 slice + P0 前置閘門預設停用（`GSO_ENABLE_LEGACY_SLICE_P0_GATES=false`）；目前由上述單一 full-eval 條件決定是否接受。
:::

## 9 個評判器

每個基準答案都由 9 個評判器組成的面板評分（`make_all_scorers` / `EXPECTED_JUDGE_SET`），每個評判器評估 SQL 正確性的不同面向：

| 評判器 | 類型 | 評估內容 |
|-------|------|-------------------|
| `syntax_validity` | code | 產生的 SQL 有效（通過 `EXPLAIN`） |
| `schema_accuracy` | LLM | 參照正確的資料表、欄位與 join |
| `logical_accuracy` | LLM | 正確的彙總、filter、GROUP BY / ORDER BY / WHERE |
| `semantic_equivalence` | LLM | 即使寫法不同，也量測與預期 SQL 相同的內容 |
| `completeness` | LLM | 完整回答問題（沒有遺漏維度／measure／filter） |
| `response_quality` | LLM | Genie 的自然語言說明準確描述 SQL 與答案 |
| `asset_routing` | code | Genie 使用正確的資產類型（metric view / TVF / table） |
| `result_correctness` | code | 傳回的結果集符合預期結果 |
| `arbiter` | LLM（條件式） | 結果不符時，判斷 ground-truth 或 Genie 的 SQL 哪一個正確 |

面板由 **3 個確定性程式碼評判器**（`syntax_validity`、`asset_routing`、`result_correctness`）與 **6 個 LLM 評判器**組成。只有當 `result_correctness` 標記不一致時才會觸發 `arbiter`；完成裁決後，所得的 **post-arbiter 準確度**是接受規則與基準比較的唯一數字。另外兩個評判器（`repeatability`、`previous_sql`）僅用於診斷，絕不驅動接受決策。

評判器 prompt 由 **MLflow Prompt Registry** 管理，為評估條件提供版本控制與可追溯性。

## Finalize：泛化與可重複性

候選設定在用於調校的問題上分數很高，可能只是過度擬合。Finalize 工作會在升級任何內容前防範此情況：

- **保留集泛化** — Preflight 會切分基準，保留約 15%（`HELD_OUT_RATIO = 0.15`）且 lever loop **看不到**的問題。Finalize 會以此保留集評估候選設定；train 與保留集的差距過大表示過度擬合。
- **可重複性** — 重新執行候選設定，確認分數穩定，而非 LLM 評分變異造成的偶然結果。
- **Champion 升級** — 每次接受的反覆都會建立 MLflow **LoggedModel** 快照；最佳者升級為 **`champion`** alias（`promote_best_model`）。Deploy 工作會將 champion 設定套用至即時 Agent。

## 收斂

符合下列三種條件之一時，lever loop 會終止：

| 狀態 | 條件 | 意義 |
|--------|-----------|---------|
| `CONVERGED` | 達到準確度目標（通常 ≥ 85%） | 最佳化成功 |
| `STALLED` | 連續反覆沒有改善 | 不太可能再進一步最佳化 |
| `MAX_ITERATIONS` | 達到反覆上限（預設 5） | 受時間限制停止 |

IQ Scanner 評估檢查 11 與 12 時會檢查終端 GSO 執行。`best_accuracy ≥ 85%` 的 `CONVERGED` 執行可滿足兩項檢查。

## 資料持久化

Auto-Optimize 將所有狀態儲存在 `GSO_CATALOG.GSO_SCHEMA` 下的 **12 個 Delta 資料表**：

| 資料表 | 內容 |
|-------|----------|
| `genie_opt_runs` | 執行中繼資料：狀態、準確度、時間戳與設定 |
| `genie_opt_iterations` | 每次反覆的評估結果 |
| `genie_opt_patches` | 產生的所有修補程式（接受與拒絕） |
| `genie_opt_suggestions` | 每次反覆的 strategist 建議 |
| `genie_opt_eval_results` | 每個問題的詳細評估結果 |
| `genie_opt_asi_results` | 每次反覆每個問題的 ASI（評判器）結果 |
| `genie_opt_benchmarks` | 基準問題定義 |
| `genie_opt_enrichments` | 主動增強資料 |
| `genie_opt_lever_configs` | 每次執行的 lever 設定 |
| `genie_opt_space_snapshots` | Space 設定快照（前後） |
| `genie_opt_failure_clusters` | 失敗模式分群 |
| `genie_opt_reflection` | Reflection buffer（有效與無效作法） |

Workbench 前端透過 `backend/routers/auto_optimize.py` 讀取這些資料；該 router 會查詢 Lakebase 同步資料表（優先），或 fallback 至透過 SP 直接查詢 Delta。

## 權限模型

最佳化工作完全以應用程式的 **Service Principal**（SP）執行。完整安全性模型（包括以下內容）請參閱[驗證與權限](/docs/platform/authentication)：

- 為何工作無法使用 OBO
- 提交工作前如何驗證使用者授權
- 需要哪些 SP 權限

## MLflow 整合

- **實驗追蹤**：每次最佳化執行都會追蹤為 MLflow 實驗
- **Prompt Registry**：評判器 prompt 在 MLflow Prompt Registry 中版本化，支援可重現的評估
- **設定版本控制**：每次接受的反覆都會建立 MLflow LoggedModel 快照；勝出的設定升級至 **`champion`** alias，並在部署時套用
- **`MLFLOW_EXPERIMENT_ID`**：在 `app.yaml` 設定，於啟動時驗證

:::warning
工作區必須啟用 MLflow Prompt Registry。若停用，Preflight 工作會以 `FEATURE_DISABLED` 失敗。
:::

## 從 UI 觸發

使用者可在 Space Detail 檢視的 **Optimize** 索引標籤觸發最佳化：

1. UI 呼叫 `GET /api/auto-optimize/permissions/{space_id}` 預先檢查 SP 存取權
2. 使用者設定選項（套用模式、levers）並按一下「Optimize」
3. `POST /api/auto-optimize/trigger` 啟動工作（請參閱[觸發流程](/docs/platform/authentication#optimization-trigger-flow)）
4. UI 輪詢 `GET /api/auto-optimize/runs/{run_id}/status` 取得進度
5. 完成後，使用者可檢閱修補程式並選擇套用或捨棄

## 原始檔

- `packages/genie-space-optimizer/` — GSO 引擎套件
- `backend/routers/auto_optimize.py` — GSO 管理的 16 個 API 端點
- `backend/services/gso_lakebase.py` — 同步資料表讀取
- `backend/main.py` — `_ensure_gso_job_run_as()` 啟動 hook
- `databricks.yml` — 最佳化 DAG 的工作定義

## 相關文件

- [驗證與權限](/docs/platform/authentication) — 以 SP 為基礎的執行模型
- [IQ Scanner](/docs/features/iq-scanner) — 檢查 11–12 評估最佳化結果
- [操作指南](/docs/platform/operations) — 管理 GSO 工作
