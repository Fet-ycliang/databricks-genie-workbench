# AGENTS.md——精靈-太空最佳化器

此`genie-space-optimizer` (GSO)套件是Auto-Optimize用於Genie Workbench.
這是自成一體的FastAPI + React以兩種方式執行的應用程式Databricks應用和a
Databricks任務(基準驅動最佳化管道).

頂層專案脈絡參見根`AGENTS.md`和`README.md`.

## 建置命令

### Python

```bash
uv sync --frozen                  # Install deps from uv.lock (strict)
uv build                          # Build the distributable wheel
uv run pytest                     # Run tests
```

### 前端

```bash
npm ci                            # Install from package-lock.json (strict)
npm run build                     # Production build
```

> 此套件在**npm** (匹配全域性公約
> 用於`frontend/`和`scripts/build.sh`)老年人Bun鎖定檔案是
> 已刪除#79. 不重新引入一個——也新增新的相依關係
> 透過`npm install --save-exact`或者先開始討論

## 套件佈局

```
src/genie_space_optimizer/
  backend/              # FastAPI app for the GSO service
  optimization/         # Benchmark-driven optimization pipeline (6 stages)
  jobs/                 # Databricks Job notebooks/tasks
  ui/                   # React frontend (Vite + npm)
```

代理技能儲存在專案一級`.claude/skills/`目錄而非
Python套件。

## 共享模組(由 Workbench 後端匯入)

`common/prompt_registry.py`是唯一真實來源,MLflow
Prompt Registry雙方使用的探測器`/permissions` (讀)試跑前
(寫入)有兩個不變量位於此處:

1. **探測 - 工作量均等 。**讀取探針MUST呼叫相同的MLflow
   SDK符號(`mlflow.genai.search_prompts`)執行 。不要呼叫
   `WorkspaceClient.api_client.do("GET", "/api/2.0/mlflow/...")`時
   Databricks移動端點,MLflow我們的探測器
自動追蹤
2. **封閉世界分類器.**任意`error_code`我們還沒明白
對映為`reason=vendor_bug / actionable_by=platform`新增一個
新程式碼是一個單行條目`_classify_exception` (或
   `_VENDOR_BUG_CODES` / `_SCOPE_CODES`凍結集合)+ 匹配分支
輸入`PermissionAlert.tsx`+ 測試。 參見根中的執行本
   `AGENTS.md` ("執行本——新.Prompt Registry錯誤程式碼出現在
prod).

## 根包的關鍵差異

- 用途**Bun** (沒有npm)用於前端
- 提交的 `uv.lock` 使用公開 PyPI registry，讓雲端部署不依賴公司內部網路。
- 若本機需要公司 proxy，請使用未納入版本控制的 uv 設定或環境變數；不要將內部 proxy URL 寫入提交的 `uv.lock`。
- 動態版本透過`uv-dynamic-versioning` (從 git 標記讀取)
- 此`_metadata.py`檔案是在建置時生成的,並且被 gitignored — 它被生成
由捆綁`artifacts.default.build`步驟,然後同步獲取

## 相依性安全政策

所有直接的相依關係都被修正在準確的版本中。 鎖定檔案必須是
二、結 論GSOpyproject 檔案共享一個硬規則 :`mlflow`
整個工作區必須解決同一版本(現今:`3.11.1`).

GSO是 uv 工作空間成員; 權威鎖定為根
`uv.lock`。沒有單獨的`packages/genie-space-optimizer/uv.lock`.

**更新Python相依性 :**

```bash
# 1. Bump the exact version in packages/genie-space-optimizer/pyproject.toml
#    (or the root pyproject.toml — workspace resolution is shared).
# 2. Refresh the workspace lock.
uv lock --upgrade-package <package-name>
git add packages/genie-space-optimizer/pyproject.toml uv.lock
```

**更新npm相依性 :**

```bash
cd packages/genie-space-optimizer
npm install <package>@<exact-version> --save-exact
git add package.json package-lock.json
```

**`npm ci`必須成功而不`--legacy-peer-deps`.**當對等點時
衝突表面,透過撞到執行時標定的狀態來修正狀態
套件到對等點範圍內的版本 —— 不為
逃生的旗幟。

## 測試

```bash
uv run pytest                           # Python unit tests (pyproject.toml)
npx vitest run                          # UI helper unit tests (vitest.config.ts)
```

### Auto-Optimize變化性測試(Bug #1, #2, #3, #4)

4份客戶可見合同受到專門測試的保護。
根號`AGENTS.md`" 節Auto-Optimize變化無常者"全合同.
在觸及其中任何檔案之前, 進行相應的測試 :

合同 執行檔案 測試
|---|---|---|
| **Bug #1** — Prompt Registry關卡`common/prompt_registry.py`, `backend/routes/trigger.py`, `jobs/run_preflight.py`, `optimization/preflight.py` | `tests/unit/test_prompt_registry_probe.py` |
| **Bug #2** — `evaluated_count`頁 次`optimization/evaluation.py` (`ArbiterAdjustedResult`), `optimization/ddl.py`, `optimization/state.py` (`write_iteration`), `backend/routes/runs.py` (`_resolve_eval_counts`) | `tests/unit/test_arbiter_adjusted_accuracy.py`, `tests/unit/test_iteration_api_contract.py`, `tests/unit/test_write_iteration_schema.py` |
| **Bug #3**——穩定排除理由程式碼 |.`optimization/evaluation.py` (`EXCLUSION_*`常數 +`RowExclusion`), `ui/lib/transparency-api.ts` (`ExclusionReasonCode`), `ui/lib/exclusions.ts` (`humanizeExclusionReason`) | `tests/unit/test_arbiter_adjusted_accuracy.py::test_exclusions_carry_stable_reason_codes`, `src/genie_space_optimizer/ui/lib/exclusions.test.ts` |
| **Bug #4**基準洩漏防火牆`optimization/leakage.py`, `optimization/afs.py` (P2), `optimization/optimizer.py` (`_DEPRECATED_mine_benchmark_example_sqls_verbatim`, `_resolve_lever5_llm_result`, `_BUG4_COUNTERS`), `optimization/harness.py` (`_apply_proactive_example_sqls`, `_seed_new_sql_snippets`, `_merge_bug4_counters`), `common/genie_client.py` (`publish_benchmarks_to_genie_space`) | `tests/unit/test_leakage_firewall.py` |

#### Bug #4——基準滲漏變數

最佳化器是在一個擱置的基準書上評估的。
兩條路徑複製了這些基準'`expected_sql`進入空間
評估、汙染培訓訊號和誇大報告
準確性 :

1. 小學:`_mine_benchmark_example_sqls`輸入`optimization/optimizer.py`
延長基準和排放`add_example_sql`提議
逐字記錄`expected_sql`. **關閉**— 函式更名為
   `_DEPRECATED_mine_benchmark_example_sqls_verbatim`被關在門後
   `GSO_ALLOW_VERBATIM_MINING=1`。所有呼叫站點被移除。
2. 中學:`_resolve_lever5_llm_result`強制`add_example_sql`
使用補丁`representative["question"]` / `representative["expected_sql"]`
當LLM返回`text_instruction`(單位:千美元)SQL- 派特根原因。
   **關閉**- 影印版的分支現在只是碰了一下
   `secondary_mining_blocked`倒數倒數
文字指示路徑。

防火牆在`optimization/leakage.py`是每條路的最後一英里守衛
寫入路徑。在新增持續可見推論的新路徑之前
內容 :

1. 決定新補丁型別是否在其中`_PATCH_TEXT_FIELDS`
   (如果其文字欄位能夠對基準內容進行合理的迴響,則應當如此。).
2. 電線`is_benchmark_leak(proposal, patch_type, corpus)`在寫入時
邊界。在拒絕呼叫時`_incr_bug4_counter("firewall_rejections")`
並壓制提案。
3. 新增一個引數化的大小寫到`test_firewall_per_patch_type`輸入
   `tests/unit/test_leakage_firewall.py`.

全套測試套裝包括: 寬度 -SQL指紋匹配,
n克近紫外線漁獲量,每帕克型形狀傳送量,
空公司安全, 已腐爛的開採執行時間錯誤, 關閉
二級採礦路徑,以及`publish_benchmarks_to_genie_space`合併
+ 離線+`[auto-optimize]`標記 + 示例- sql 映象守護。

**新增新的排除理由程式碼時:**
1. 新增常數到`optimization/evaluation.py` (Python)
2. 擴充套件`ExclusionReasonCode`工會`ui/lib/transparency-api.ts` (TS 翻譯)
3. 新增一個`case`輸入`humanizeExclusionReason`輸入`ui/lib/exclusions.ts`
4. 新增覆蓋到`test_arbiter_adjusted_accuracy.py`和`exclusions.test.ts`
5. 伺服器和UI必須在相同的公關中運送新程式碼,否則將陳舊
客戶生成原始snake_case字串(可接受倒置,不理想).

**新增新的重複計數字段時 :**
1. 將列新增到`optimization/ddl.py` AND `_migrate_add_columns`輸入`state.py`
2. 管道透過`write_iteration()`
3. 擴充套件`_resolve_eval_counts()`輸入`backend/routes/runs.py`
4. 兩臺Pydantic 上的映象(`backend/models.py`)電話和電話(`ui/lib/transparency-api.ts`)模型
5. 新增測試到`test_write_iteration_schema.py` AND `test_iteration_api_contract.py`

## IQ Scan整合(Epic #179)

樂觀者消費IQ Scan在執行的兩個階段發出訊號
用於Hoc三角洲分析的一對快照。
`iq_scan/` (純評分)和`optimization/scan_snapshots.py` (統一Delta
永續性)後端`scanner`現時服務
`iq_scan.scoring.calculate_score`避免交叉組合

### 試跑前分步驟——`preflight_run_iq_scan`

插入於`preflight_fetch_config`和`preflight_collect_uc_metadata`
輸入`optimization/preflight.py`。行為:

- **Check 1 (存在資料來源)硬塊**用方便使用者的執行
  `RuntimeError`在完成任何UC後設資料工作之前。
- **Check 10 (10+基準問題)僅警告。** `MIN_VALID_BENCHMARKS = 5`
時間`optimization/preflight.py`是認證後的權威大門;
合成基準生成仍然充斥著新鮮空間.
- 寫入`phase='preflight'`改為`genie_opt_scan_snapshots` BEFORE聯合國
硬塊,所以失敗的試跑前可以審計。
- 計算`recommended_levers`=聯邦CTA- 供應槓桿清單
  (從“Fix with Optimation”的深鏈)和由下列因素暗示的槓桿:
  failing/warning檢查透過`SCAN_CHECK_TO_LEVERS`輸入
  `common/config.py`.

### 戰略訊號(4個狹義類別)

戰略家看到一個壓縮摘要——而不是完整的12檢查結果——透過
`iq_scan_findings`輸入`_build_context_data`:

1. `score` / `maturity`- 準備頭條
2. `ceilings`——全空間預警.(資料來源數 > 12,實體比對
接近目標120/space蓋,文字提示長度)
3. `rls_tables`- 表標為:RLS-管理著(實體匹配為
所以戰略家應該更喜歡其他槓桿)
4. `coverage_gaps`- 檢查結果失敗的簡短清單
5. `recommended_levers`- 由下列因素暗示的槓桿身份:failing/warning檢查

IQ掃描結果為**快速上下文,而不是提議**- 此Bug #4基準
滲漏防火牆不適用。

### 領帶斷裂器`rank_clusters`

`optimization/optimizer.py::rank_clusters`接受可選的
`recommended_levers: set[int] | None`當兩個叢集有影響分數時
內部`_RANK_TIEBREAK_THRESHOLD = 1.0`,其隱含槓桿的叢集
(透過`_map_to_lever`)與`recommended_levers`贏了。
按撞擊得分排列的絕對排名保留在閾值之外.

### 試跑後鉤

`run_postflight_scan`輸入`optimization/scan_snapshots.py`立即開火
在每一個終端狀態寫入之前`harness.py` (CONVERGED, STALLED,
MAX_ITERATIONS)柔軟的:每個例外都被抓住並記錄下來
掃描失敗, 絕不阻斷終端狀態寫入 。 寫入
`phase='postflight'`已鍵入`(run_id, phase)`重試是獨斷專行的

### 特性旗+推出

兩座城門的融合:

|旗 | 範圍 | 預設 |
|---|---|---|
| `GSO_ENABLE_IQ_SCAN_PREFLIGHT`+ 試跑前分步驟+試跑後鉤 + 試跑後鉤`false` |
| `GSO_ENABLE_IQ_SCAN_STRATEGIST`戰略上下文塊 + 斷結器 + QQ`false` |

兩者分析出與套件其他部分相同的真實形狀
(`{"1","true","yes","on"}`,對大小寫不敏感). 試跑後有意分享
試跑前旗幟——試跑後無相應試跑前旗幟的行將
打破三角洲風景.

**四發售序列:**

1. **Release N.**所有7個公關合並,兩面旗都預設`false`行為
單位和對等測試不會驗證迴歸
2. **Release N+1.** `GSO_ENABLE_IQ_SCAN_PREFLIGHT=true`預設值
觀察掃描延遲(`PREFLIGHT_IQ_SCAN_COMPLETE`階段時間)(單位:千美元)
1周 此時試跑前Check 1硬塊和快照
表格開始填充試跑前+後試跑對。
遠離戰略家LLM仍然看到同樣的13個上下文塊
今時.
3. **Release N+2.** `GSO_ENABLE_IQ_SCAN_STRATEGIST=true`預設值
   A/B比較策略性槓桿選擇精度和
新建上下文塊 + 斷線符 。 第14 個上下文塊(`iq_scan_findings`)
成為戰略家即時和斷結器啟用的一部分。
4. **Release N+3.**完全刪除兩面旗幟 。`calculate_score`執行
無條件在每跑。

### 擁有合同的檔案

QQ 檔案 角色 QQ
|---|---|
| `iq_scan/scoring.py`• 純評分——透過代表團與後端掃描器共享
| `common/config.py` | `SCAN_CHECK_TO_LEVERS`, `TABLE_SCAN_SNAPSHOTS` |
| `optimization/scan_snapshots.py`*                                   Delta寫入器 + 試跑後幫助器 {}
| `optimization/preflight.py` | `preflight_run_iq_scan`子步驟
| `optimization/optimizer.py` | `_format_iq_scan_findings`, `_build_context_data`鉤子`rank_clusters`平手決勝
| `optimization/harness.py`* * * * 管道`iq_scan_recommended_levers` + `iq_scan_summary`結束`_run_preflight` → `_run_lever_loop`; 試跑後起火鉤QQ
| `optimization/applier.py` | `_table_has_rls` / `_column_has_rls`——跳過實體匹配RLS- 管理著桌子,所以掃描RLS警告與應用程式的實際行為相匹配 QQ

### 本套裝範圍之外(其他小組跟蹤)

- 前端修補代理UI刪除和“有最佳化效果”CTA
  (由前端團隊擁有;GSO只曝光後端合同).
- 執行細節pre/postIQ 三角形部件(GSO保證每跑兩行;
部件本身是一個前端可交付).
- 迴轉根`docs/`審計(平面檔案現在存檔於`docs/archives/`;
一、導 言`06-fix-agent.md`當Fix Agent離開UI).
- 端到端校驗在`tests/test_e2e_deployed.py`.

### 評價掛防(預設 ON)

* 變數 * 預設 * 目的 *
|---|---|---|
| `GENIE_SPACE_OPTIMIZER_EVAL_LLM_TIMEOUT_SECONDS` | `600`按請求HTTP超時到OpenAI法官打電話來
| `GENIE_SPACE_OPTIMIZER_EVAL_ADAPTIVE_CONCURRENCY` | `true`QQ 啟用每端貨幣級階梯(8 = 3 = 1名計分員). |
| `GENIE_SPACE_OPTIMIZER_EVAL_SCORER_WORKERS_ATTEMPT_{1,2,3}` | `8`, `3`, `1`· 必要時超越個別等級。
| `GENIE_SPACE_OPTIMIZER_EVAL_DATA_WORKERS_ATTEMPT_{1,2,3}` | `1`, `1`, `1`覆蓋任意資料工人。
| `GENIE_SPACE_OPTIMIZER_EVAL_WATCHDOG_ENABLED` | `true`環繞`mlflow.genai.evaluate`在最後期限監督。
| `GENIE_SPACE_OPTIMIZER_EVAL_WATCHDOG_PER_CALL_BUDGET_SECONDS` | `90`每行×記分機預算輸入截止計算.
| `GENIE_SPACE_OPTIMIZER_EVAL_WATCHDOG_FLOOR_SECONDS` | `600`* 最低監督期限(10分鐘). |
| `GENIE_SPACE_OPTIMIZER_EVAL_WATCHDOG_CAP_SECONDS` | `7200`最大監督期限(2小時). |
| `GENIE_SPACE_OPTIMIZER_EVAL_DISABLE_LITELLM_RETRIES` | `true`QQ 設定`LITELLM_NUM_RETRIES=0`在 val 期間防止堆疊到頂部MLflow重試。

所有預設為 Production- on。 僅在本地複製或除錯特定問題時單獨禁用 。
