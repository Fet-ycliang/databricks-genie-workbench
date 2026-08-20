# 07 — MLflow觀察和法官

## 目的

MLflow是最佳化器的**取證室**。每個分數、追蹤、法官裁決、閘門裁決和配置快照都記錄下來,這樣整個執行都可以在事後檢查——由操作員、SA或客戶審查員檢查。MLflow面積GSO取決於並解釋每個部件是如何使用的。

> **心理框架**
> 如果一個利益攸關方問“你為什麼要改變這個?” 答案是檔案在MLflow不是一個故事。

## 此MLflow堆疊在一格

```mermaid
flowchart TB
    subgraph EXP [Experiment]
        RUN[Parent run<br/>tagged with space + revision]
        CHILD1[Operator-facing run<br/>transcript + bundle]
        CHILD2[Scoring run<br/>per-iteration scoreboards]
        CHILD3[Judge runs<br/>CODE + LLM verdicts]
        RUN --> CHILD1
        RUN --> CHILD2
        RUN --> CHILD3
    end

    subgraph DATA [Datasets — UC]
        BENCH_T[(train benchmark)]
        BENCH_H[(held_out benchmark)]
    end

    subgraph EVID [Evidence assets]
        TRACES[Traces<br/>+ feedback per question]
        ARTIFACTS[Per-stage JSON artifacts]
        LM[LoggedModel snapshots]
        BUNDLE[Phase H postmortem bundle]
        TRANS[operator_transcript.md]
    end

    DATA --> CHILD2
    CHILD2 --> TRACES
    CHILD3 --> TRACES
    TRACES --> ARTIFACTS
    ARTIFACTS --> LM
    ARTIFACTS --> BUNDLE
    ARTIFACTS --> TRANS

    classDef section fill:#0f172a,stroke:#06b6d4,color:#e2e8f0
    class RUN,CHILD1,CHILD2,CHILD3,BENCH_T,BENCH_H,TRACES,ARTIFACTS,LM,BUNDLE,TRANS section
```

## 1. 實驗和執行角色

GSO開啟**一個MLflow試驗Genie Space最佳化上下文**和用途**鍵入子執行**以分別關注。

|執行角色|目的|住在這裡|
|----------|---------|---------|
|家長|標記 :`space_id`, `space_revision`, `lever_set`, `gain_floor`, `repeatability_n`。持有操作員記錄和執行輸出捆綁。|實驗的頂端|
|接線員|人可讀的敘述——筆錄,決定摘要,狀態.|父母的子女|
|分數|每個評價透過在此寫一個結構化的記分牌+痕跡+反饋.|父母的子女|
|法官|每位法官在此撰寫其裁決和理由,以判斷的線索為依據。|得分兒童|
|可重複性|每一次可重複的考試中,有一個得分的孩子。|即將完成的兒童|
|部署|交叉決定追蹤和PATCH記錄。|父母的子女|

角色定義如下:[`optimization/run_output_contract.py`](../../src/genie_space_optimizer/optimization/run_output_contract.py)用於`_run_*`幫助[`optimization/harness.py`](../../src/genie_space_optimizer/optimization/harness.py).

## 2. UC評價資料集

基準是頭等艙**`mlflow.genai.datasets`**儲存於Unity Catalog這意味著:

- 管理他們(catalog/schema應用許可權).
- 已經定型了(每個`genie generate-benchmarks`生成新版本).
- 他們可以在MLflow UI.
- 它們可透過下列方式參考:`mlflow.genai.evaluate()`直接,在執行的後設資料中捕獲資料集版本.

此`train`和`held_out`拆分是同一資料集上的列;`mlflow.genai.evaluate`以拆分方式呼叫過濾器,所以在[03 — 試跑前、基準、濃縮](03-preflight-benchmark-enrichment.md)在程式碼和程式碼中執行MLflow後設資料。

## 3. 評價呼籲

最佳化者的評價切入點是`run_evaluation`輸入[`optimization/evaluation.py`](../../src/genie_space_optimizer/optimization/evaluation.py),它包起來`mlflow.genai.evaluate(...)`重試處理(`_run_evaluate_with_retries`)和專案的計分板。

```mermaid
flowchart LR
    Q[Benchmark row] --> SPACE[Genie Space<br/>under test]
    SPACE --> TRACE["@mlflow.trace<br/>captures SQL + result"]
    TRACE --> CODE[CODE judges]
    TRACE --> LLM[LLM judges]
    CODE --> FB1[mlflow.log_feedback<br/>per trace]
    LLM --> FB2[mlflow.log_feedback<br/>per trace]
    FB1 --> SCORE[Scoreboard row]
    FB2 --> SCORE
```

每個Genie Space援引在 a 下進行`@mlflow.trace`因此,整個堆疊——自然語言問題,生成SQL倉儲結果 法官判決 暫時性 是一個可航行的痕跡

## 4. 計分員和法官

最佳化者透過`make_all_scorers`輸入[`optimization/scorers/__init__.py`](../../src/genie_space_optimizer/optimization/scorers/__init__.py)。兩個班:

### 4.1 CODE法官

決定性Python檢查,他們檢查每張評估證, 並給出布林的判決和理由。

例項:

- **`sql_executes`**: 已生成SQL執行無錯誤 ?
- **`result_schema_matches`**:返回的列集是否符合預期的列集?
- **`uses_expected_tables`**顯示:SQL參考本問題家庭的預期表格?

CODE法官是便宜、快捷和必要的——他們立即抓住系統性倒退,不相依LLM可供使用。

### 4.2 LLM法官

利用該專案的基建模型端點的模範級法官,他們產生判決加一個*判決理由*成為追蹤上的反饋字串。

例項:

- **`answer_matches_business_intent`**:無論措辭如何,答案是否意味著問題所要求的內容?
- **`metric_view_picked_correctly`**: 做過SQL透過正確的度量檢視的路徑 ?
- **`null_and_edge_case_handling`**: 反應是否明智地處理空結果?

LLM法官的忠誠度較高,但有名聲。LLM- 判斷差異

### 4.3 仲裁員

何時CODE和LLM法官不同意,一個**仲裁員**以規則優先和最終規則相結合的方式解決判決LLM透過。輸出為**仲裁員後準確性**- 使用的單數。`decide_acceptance`.

接受只考慮仲裁人後的準確性,而不是任何個別法官的訊號。這是有意的:仲裁者是“得分實際移動”的單一真理來源。

```mermaid
flowchart LR
    CODE[CODE judges] --> ARB[Arbiter]
    LLM[LLM judges] --> ARB
    ARB --> POST[Post-arbiter<br/>accuracy]
    POST --> ACC[decide_acceptance]
```

## 5. 追蹤反饋

`mlflow.log_feedback(trace_id=..., name=..., value=..., rationale=...)`是最佳化者使評價可以審計的主要工具。

每個法官都對其判斷的痕跡提供反饋,每個門庭裁決都對它提出的提議提供反饋。acceptance/rollback將反饋附加到迭代的評分執行中.

幫助者 :

- `log_gate_feedback_on_traces`——閘門決定成為微量級反饋,因此審查者可以開啟一個微量,並立即看到"這個答案失敗了,因為閘門L4拒絕加入更改".
- `log_asi_feedback_on_traces`行動-戰略-參考說明(戰略家的推理線索)成為微量反饋,所以*為什麼*以上下文保留每個迭代。

## 6. 記錄模式快照

每個被接受的重複登記冊a**記錄模式**所選空間配置的快照 。

- 可版本(每個被接受的迭代都有一個新版本).
- 可比較(`mlflow.models.diff`版本之間).
- 提倡(聯合國`champion`最後摺疊版的別名點).
- 可移植(註冊模型跨越工作空間;這是跨env部署所攜帶的).

loggedModel是最佳化者對"被證明的配置到底是什麼?"的回答.

```mermaid
flowchart LR
    IT1[Iteration 1<br/>accepted] --> V1[LoggedModel v1]
    IT2[Iteration 2<br/>rolled back] -.no snapshot.-> V1
    IT3[Iteration 3<br/>accepted] --> V2[LoggedModel v2]
    IT4[Iteration 4<br/>accepted] --> V3[LoggedModel v3]
    V3 -->|finalize promotes| CHAMP[champion alias → v3]
```

## 7. 建議Phase H死後倉庫

執行完成後,一個結構化的驗屍包被寫給MLflow作為單一的文物樹。

|檔案|目錄|
|------|---------|
| `operator_transcript.md` |人可讀的縱橫敘述|
| `decision_trace_all.json` |每個門的判決和接受判決,結構化|
| `scoreboard.json` |三角洲最後記分牌|
| `space_config.json` |最後候選人配置|
| `space_config_diff.json` |從原始補丁到最終補丁|
| `reflection_log.json` |所有重複的反射條目|
| `repeatability_summary.json` | Mean/variance從最後確定|
| `held_out_summary.json` |擱置分數和過度適應分析|

驗屍包是你交給審校的文物 和文物`mlflow_artifact_anchor.py`下游工具的參考文獻。

## 8. 運算子

`operator_transcript.md`是任何讀數最多的文物GSO執行。Markdown每個管道的每個階段有一個區段,每個槓桿-loop迭代一個區塊。每個區塊包含:

- 行動組和理由。
- 提議試圖, 與大門判決。
- 應用補丁摘要.
- Pre/post在pp中以收益計分。
- 接受判決和反思摘要。
- 追蹤連結,審查人員可以鑽進去。

筆錄是最佳化者的"展示你的作品"頁面,它的存在是為了讓執行*敘事*可解釋,而不只是資料可解釋。

## 9. 審查會議

最終階段將開啟**MLflowGenAI 審查會議**將追蹤、反饋和死後 捆綁成一個單一的儀表板URL. 人類評論員使用此方法:

- 檢查一下最糟糕的倒退
- 誦此法師道理.
- 校驗被擱置的分數看對了
- 決定是否批准部署。

審查會議將原始證據變成一種準備就緒的經驗。

## 10. 審計軌跡

歸根結底,一個審計師 追問"為什麼這樣"Genie Space像今天這樣"可以走路嗎?

```
Genie Space behavior
  ↓
Champion LoggedModel (current alias)
  ↓
Finalize run (held_out + repeatability)
  ↓
Lever loop run (per-iteration accept/rollback decisions)
  ↓
RCA ledger + reflection log (why each iteration tried what it tried)
  ↓
Trace feedback (per-question judge verdicts and gate decisions)
  ↓
Benchmark dataset version in UC (the contract being satisfied)
  ↓
Original space config snapshot (what we started from)
```

這個鏈條的每一個環節都是MLflow文物或痕跡。

## 什麼?MLflow給出最佳化者

|能力| MLflow原始內容|用於|
|-----------|-----------------|---------|
|實驗跟蹤|實驗、執行、標記|組織每個空間最佳化歷史|
|版本的 eval 資料| `mlflow.genai.datasets` (統一) | Train/held-out基準|
|評價安排| `mlflow.genai.evaluate` |透過計分板執行基準|
|問題可觀察性| `@mlflow.trace` + `mlflow.log_feedback` |追蹤Genie傳喚和判決|
|配置版本|記錄模式|B. 對已接受候選人的抽查|
|晉升|註冊型號+別名|冠軍/ 橫跨內河航母|
|審校經驗|GenAI 審查會議|人類簽名|

## 常見誤讀(避免)

- **"MLflow是一個監測層。"**這是,但更重要的是它是*審計*和*晉升*層。最佳化器相依MLflow作為使索賠可以核實的基礎。
- **"追蹤是很好的。"**沒有痕跡,門的判決和法官的判決 沒有什麼可附加的。跟蹤是審計線索的連線組織。
- **"LoggedModel是用於ML模型".**是 最佳治療Genie Space配置是一類模型。同樣的原始應用是因為同樣的問題適用:哪個版本,是誰推廣的,什麼證據支援升級。

## 下一步

- 讀取[01 — 最佳化精神模型](01-optimizer-mental-model.md)為了如何談論MLflow與利害相關者進行交流,而不會陷入工具術語。
- 讀取[04 — Lever Loop and theRCA程序spine](04-lever-loop-rca-process-spine.md)看看哪個階段生產出什麼文物
- 讀取[06——完成,可重複,部署.](06-finalize-repeatability-deploy.md)(原始內容存檔於2019-03-21). UNESCO.
