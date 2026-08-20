# Auto-Optimize（GSO）

Auto-Optimize 是基準測試驅動的最佳化管線，會量測 Genie Space 準確度、診斷失敗，並反覆套用中繼資料修補程式，直到達到品質門檻。 It is powered by the Genie Space Optimizer (GSO) engine — a separate Python package at `packages/genie-space-optimizer/`.

## 概觀

不同於 [IQ Scanner](05-iq-scanner.md) (which produces instant rule-based findings), Auto-Optimize runs a **closed-loop pipeline**: it generates benchmarks, evaluates Genie's generated SQL against expected answers using specialized judges, identifies failure patterns, proposes and tests metadata changes, and only commits changes that pass multi-stage evaluation gates.

## 6 項工作管線

最佳化會以 Databricks Lakeflow Job 執行，包含六個循序工作：

```
┌───────────┐   ┌──────────┐   ┌────────────┐   ┌────────────┐   ┌──────────┐   ┌────────┐
│ Preflight │──▶│ Baseline │──▶│ Enrichment │──▶│ Lever Loop │──▶│ Finalize │──▶│ Deploy │
│           │   │   Eval   │   │            │   │            │   │          │   │        │
└───────────┘   └──────────┘   └────────────┘   └────────────┘   └──────────┘   └────────┘
     1               2               3                4               5             6
```

### 工作詳細資料

| # | 工作 | 用途 | 主要動作 |
|---|------|---------|-------------|
| 1 | **Preflight** | 驗證先決條件 | Check SP permissions, verify benchmark questions, validate table access, ensure Prompt Registry is enabled |
| 2 | **Baseline Evaluation** | 量測目前準確度 | Run all benchmark questions through Genie, evaluate with 9 judges, establish baseline score |
| 3 | **Enrichment** | 收集最佳化情境 | Proactive metadata enrichment — profile tables, analyze query patterns, identify improvement opportunities |
| 4 | **Lever Loop** | 反覆最佳化 | The core loop: RCA-ground failures → cluster → pick one action group (cluster + lever) → generate patches → safety gates → apply → re-evaluate → accept or roll back |
| 5 | **Finalize** | 整合結果 | Merge accepted patches, validate final configuration, compute final accuracy |
| 6 | **Deploy** | Apply to space | Optionally apply the optimized configuration to the live Genie Space |

## Levers

Levers 是最佳化器可套用的中繼資料變更類別。 **Lever 0 (Proactive Enrichment)** always runs first — in the Enrichment task — and is not user-selectable. **Levers 1–6** are the adaptive levers the lever loop chooses from; they can be selected per run from the Optimize tab.

| Lever | 名稱 | 目標 | 範例 |
|-------|------|--------|----------|
| **0** | Proactive Enrichment *(always-on)* | UC metadata the space doesn't yet inline | Table/column descriptions, glossary terms, UC tags — non-behavioral context only |
| **1** | Tables & Columns | 資料表 allowlist + 每欄位中繼資料 | 新增資料表、新增欄位同義詞／別名、標記已淘汰欄位 |
| **2** | Metric Views | 受治理的 metric 定義 | 為常見彙總新增或改善 metric view |
| **3** | Table-Valued Functions | 參數化 SQL 模式 | 為重複的查詢形狀註冊 TVF |
| **4** | Join Specifications | 資料表關聯 | 新增或修正 join 規格／偏好的 join key |
| **5** | Genie Space Instructions | Natural-language guidance | Add a domain term, routing rule, or guardrail to the instructions block |
| **6** | SQL Expressions | 範例 SQL 程式庫 | 新增實作範例、取代過時範例 |

Lever loop 的 **strategist** 會分析目前的失敗模式，選取最可能處理問題的 lever。

## Lever Loop

Auto-Optimize 的核心是以證據為依據的反覆流程 — **measure, diagnose, intervene, prove, learn** — that never changes the space on a hunch:

```
 Diagnose  ──▶  Cluster  ──▶  Intervene   ──▶  Gate + Apply  ──▶   Prove    ──▶  Accept / Rollback
 (RCA the       (group       (one action       (safety gates      (re-eval on     (+ write a
  failures)      failures)    group)            → patch config)    train set)      reflection)
```

1. **診斷** — 對每個失敗的基準問題，最佳化器從追蹤資料建立根本原因（RCA）帳冊：Genie 撰寫的 SQL、評判器判定，以及使用的資料表／join。
2. **分群** — 將具有相同根本原因的失敗分組，讓一個修補程式可以修正整個主題。
3. **介入** — strategist 每次反覆只承諾**一個**動作群組（cluster 搭配 lever）。一次只變更一項，能清楚歸因因果關係。
4. **閘門 + 套用** — 提出的修補程式先通過下列安全閘門；倖存者套用至候選設定，並保留反覆前快照以便復原。
5. **Prove** — the train benchmark is re-evaluated through the patched space with the same judge panel.
6. **接受／學習** — 下列接受規則會保留或復原變更，並以 reflection 記錄有效作法，讓 strategist 不再重走死路。

## 接受：分數真的改善了嗎？

每次反覆都由單一明確規則決定保留或捨棄 (`decide_acceptance`): the **post-arbiter accuracy** of the patched space must beat the carried baseline by at least a gain floor.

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

提出的修補程式在套用前必須通過安全閘門管線 (`GATE_PIPELINE_ORDER`). Only survivors get applied and evaluated:

| 閘門 | 檢查內容 |
|------|----------------|
| `intra_ag_dedup` | 合併動作群組內重複的提案 |
| `lever5_structural` | 拒絕內容為空的修補提案（沒有 `patch_text`／`value`／`new_text`／`example_sql`） |
| `rca_groundedness` | 修補程式必須帶有 `rca_id`，連結至分群 RCA 結果——不可猜測 |
| `blast_radius` | 限制單一修補程式可觸及的不同資料表數量（預設 5） |
| `content_fingerprint_dedup` | 捨棄內容 fingerprint 已復原過的修補程式 |
| `dead_on_arrival` | 捨棄 no-op 修補程式（不會變更設定），並記錄其 signature |

> `slice`, `p0`, `full`, `held_out`, and `enrichment` are evaluation **scopes**, not gates. The older slice + P0 pre-gates are disabled by default (`GSO_ENABLE_LEGACY_SLICE_P0_GATES=false`); acceptance is now decided by the single full-eval criterion above.

## 9 個評判器

每個基準答案都由 9 個評判器組成的面板評分 (`make_all_scorers` / `EXPECTED_JUDGE_SET`), each evaluating a different dimension of SQL correctness:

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
- **Champion promotion** — each accepted iteration is snapshotted as an MLflow **LoggedModel**; the best is promoted to the **`champion`** alias (`promote_best_model`). The Deploy task applies that champion config to the live space.

## 收斂

符合下列三種條件之一時，lever loop 會終止：

| 狀態 | 條件 | 意義 |
|--------|-----------|---------|
| `CONVERGED` | Accuracy target reached (typically ≥ 85%) | 最佳化成功 |
| `STALLED` | No improvement across consecutive iterations | 不太可能再進一步最佳化 |
| `MAX_ITERATIONS` | Iteration limit reached (default 5) | 受時間限制停止 |

IQ Scanner 會檢查終端 GSO 執行 when evaluating checks 11 and 12. A `CONVERGED` run with `best_accuracy ≥ 85%` satisfies both checks.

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

Workbench 前端透過 `backend/routers/auto_optimize.py`, which queries Lakebase synced tables (preferred) or falls back to direct Delta queries via the SP.

## 權限模型

最佳化工作完全以應用程式的 **Service Principal**（SP）執行。 See [Authentication & Permissions](03-authentication-and-permissions.md) for the full security model, including:

- 為何工作無法使用 OBO
- 提交工作前如何驗證使用者授權
- 需要哪些 SP 權限

## MLflow 整合

- **實驗追蹤**：每次最佳化執行都會追蹤為 MLflow 實驗
- **Prompt Registry**：評判器 prompt 在 MLflow Prompt Registry 中版本化，支援可重現的評估
- **設定版本控制**：每次接受的反覆都會建立 MLflow LoggedModel 快照；勝出的設定升級至 **`champion`** alias，並在部署時套用
- **`MLFLOW_EXPERIMENT_ID`**：在 `app.yaml` 設定，於啟動時驗證

> MLflow Prompt Registry must be enabled on the workspace. If disabled, the preflight task will fail with `FEATURE_DISABLED`.

## 從 UI 觸發

使用者可在 **Optimize** 索引標籤觸發最佳化： in the Space Detail view:

1. UI 呼叫 `GET /api/auto-optimize/permissions/{space_id}` 預先檢查 SP 存取權
2. User configures options (apply mode, levers, and optional LLM model) and clicks "Optimize"
3. `POST /api/auto-optimize/trigger` starts the job (see [trigger flow](03-authentication-and-permissions.md#optimization-trigger-flow))
4. UI 輪詢 `GET /api/auto-optimize/runs/{run_id}/status` 取得進度
5. 完成後，使用者可檢閱修補程式並選擇套用或捨棄

## Model Selection

Auto-Optimize can run with a per-run `llm_model` selected from the curated compatibility list returned by `GET /api/models`. If the trigger request omits `llm_model`, the backend uses the workspace-wide `LLM_MODEL` default.

Selected models are validated against the curated compatibility list before job submission. The shared list also serves Create Agent, so GPT 5.5 endpoints are intentionally excluded until Create Agent supports the Responses API tool-calling shape. The chosen model is stored on `genie_opt_runs.llm_model`, passed through the GSO job widgets, and shown in optimization history.

## 原始檔

- `packages/genie-space-optimizer/` — GSO 引擎套件
- `backend/routers/auto_optimize.py` — 16 API endpoints for GSO 管理
- `backend/services/gso_lakebase.py` — 同步資料表讀取
- `backend/main.py` — `_ensure_gso_job_run_as()` 啟動 hook
- `databricks.yml` — 最佳化 DAG 的工作定義

## 相關文件

- [Authentication & Permissions](03-authentication-and-permissions.md) — SP-based execution model
- [IQ Scanner](05-iq-scanner.md) — checks 11–12 evaluate optimization results
- [Operations Guide](09-operations-guide.md) — managing the GSO job
