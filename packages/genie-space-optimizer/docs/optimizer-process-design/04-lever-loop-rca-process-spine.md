# 04 — Lever Loop and theRCA程序spine

## 目的

槓桿迴圈是最佳化器所在*以為*該檔案解釋了第11階段**過程脊椎**迴圈的每個迴圈, 為什麼每個階段都存在, 以及它產生的什麼文物。

> **單行框**
> 槓桿迴圈的一個迭代是一個有控制的實驗:假設 – 干預 – 判斷測量 – 保留或回滾 – 記錄用於未來的迭代.

這11個階段來自`PROCESS_STAGE_ORDER`輸入[`optimization/run_output_contract.py`](../../src/genie_space_optimizer/optimization/run_output_contract.py)2. 授權每個階段的內部階段登記冊pre/post文物合同為`STAGES`輸入[`optimization/stages/_registry.py`](../../src/genie_space_optimizer/optimization/stages/_registry.py).

## spine程序

```mermaid
flowchart TB
    S1[1 Evaluation State] --> S2[2 RCA Evidence]
    S2 --> S3[3 Cluster Formation]
    S3 --> S4[4 Action Group Selection]
    S4 --> S5[5 Proposal Generation]
    S5 --> S6[6 Safety Gates]
    S6 --> S7[7 Applied Patches]
    S7 --> S8[8 Post-Patch Evaluation]
    S8 --> S9[9 Acceptance / Rollback]
    S9 --> S10[10 Learning / Next Action]
    S10 --> S11[11 Contract Health]
    S11 -->|next iteration| S1

    classDef diag fill:#0f172a,stroke:#06b6d4,color:#e2e8f0
    classDef plan fill:#0f172a,stroke:#f59e0b,color:#e2e8f0
    classDef act fill:#0f172a,stroke:#ef4444,color:#e2e8f0
    classDef judge fill:#064e3b,stroke:#10b981,color:#ecfdf5
    classDef learn fill:#172554,stroke:#3b82f6,color:#dbeafe
    class S1,S2,S3 diag
    class S4,S5,S6 plan
    class S7 act
    class S8,S9 judge
    class S10,S11 learn
```

## 第一階段——評價國

**普通語言 :**"現在的記分牌是什麼,自從上次重複之後又有什麼變化?"

**為什麼它存在:**以後每個階段都需要電流pass/fail第一階段凍結了在迭代頂端的視線,RCA組合在穩定的快照上

**輸入 :**承載基準記分牌,在重複記分牌之前(如果有的話).

**產出:** `evaluation_state.json`和運動三角洲。

**資料來源:**階段助手[`optimization/stages/`](../../src/genie_space_optimizer/optimization/stages/).

## 第2階段——RCA證據

**普通語言 :**"為什麼每個失敗的問題都失敗了?"

**為什麼它存在:**沒有結構化賬戶*為什麼*,每個補丁都是猜測。SQL,列引用, 連線路徑, 匹配指令, 和法官的判決, 並寫一個結構化行**RCA分類賬**.

**產出:**

- `rca_ledger.json`結構化故障行:問題,觀察SQL,觀測結果,判斷結果,假設的根因型別(缺少列同義詞、錯誤的度量檢視、指令漏洞等。).
- `rca_execution_plan.json`- 透過分類賬得出`build_rca_execution_plans`,這是一個優先計劃,其根本原因需要解決,並且每個地圖都要加以利用。

**資料來源:** `build_rca_ledger`輸入[`optimization/rca.py`](../../src/genie_space_optimizer/optimization/rca.py); `build_rca_execution_plans`輸入[`optimization/rca_execution.py`](../../src/genie_space_optimizer/optimization/rca_execution.py).

```mermaid
flowchart LR
    F[Failed question] --> T[Trace + SQL + judges]
    T --> CL[Classifier:<br/>root cause type]
    CL --> ROW[RCA ledger row]
    ROW --> PLAN[Execution plan:<br/>root cause → lever]
```

## 第3階段——叢集形成

**普通語言 :**"將相似的失敗組合在一起,這樣最佳化器就可以同時修復許多".

**為什麼它存在:**將每個失敗的問題當作自己的問題解決是昂貴的,常常是重複的。RCA按根排列的行引起簽名,所以單個補丁可以處理*主題*失敗。

**產出:** `clusters.json`- 一組有共同根源的失敗和槓桿建議,按影響排序(每個補丁解決失敗).

**資料來源:** `cluster_failures`和`rank_clusters`輸入[`optimization/optimizer.py`](../../src/genie_space_optimizer/optimization/optimizer.py).

## 第4階段——選擇行動小組

**普通語言 :**"選擇一個干預來嘗試這種重複"

**為什麼它存在:**受控實驗一次改變一個變數。第四階段選擇一個變數*動作組*– 典型的組合+槓桿組合– 並承諾只嘗試這種迭代。 其他組合等待它們的轉向。

**為什麼一次一個:**如果兩個變化一起運出,得分移動,則不能說哪個變化移動了它. 最佳化器透過將自身限制在單個動作組來保持因果歸屬清潔.

**產出:** `action_group.json`與選定的叢集、槓桿和理由。

**資料來源:** `_call_llm_for_adaptive_strategy`輸入[`optimization/optimizer.py`](../../src/genie_space_optimizer/optimization/optimizer.py),以先前的反省條目為準。

## 第5階段——提案的產生

**普通語言 :**"把行動組變成具體的補丁JSON."

**為什麼它存在:**動作組是一個目標("解決收入問題錯誤的對照組"); 提案是一種統一的diff風格JSON更改空間配置,如果應用,將涉及目標。第5階段將產生一個或多個提案,每個提案都標在一個槓桿上。

**產出:** `proposals.json`——每個槓桿的候選補丁集列表,包含補丁操作(`add` / `replace` / `remove`)和空間配置中的目標路徑。

**資料來源:** `generate_proposals_from_strategy`輸入[`optimization/optimizer.py`](../../src/genie_space_optimizer/optimization/optimizer.py).

## 第六階段——安全門

**普通語言 :**"每個補丁都要靠自己的方式"

**為什麼它存在:**一個提議只是猜測,直到它透過大門。第6階段透過一系列獨立檢查提出漏斗建議;只有倖存者才成為應用補丁。

```mermaid
flowchart TB
    P[Proposals] --> G1[Causal grounding<br/>does an RCA row support this patch?]
    G1 --> G2[Blast radius<br/>does it modify only<br/>scoped paths?]
    G2 --> G3[Patch cap<br/>is the change set<br/>under the budget?]
    G3 --> G4[Teaching safety<br/>does an instruction<br/>conflict with another?]
    G4 --> G5[Leakage firewall<br/>is anything from<br/>held-out leaking?]
    G5 --> G6[Structural gates<br/>does the patch produce<br/>valid space config?]
    G6 --> G7[Regression guardrail<br/>any obvious break to<br/>prior accepted theme?]
    G7 --> SURV[Surviving<br/>patch set]

    classDef gate fill:#1e293b,stroke:#f59e0b,color:#fef3c7
    class G1,G2,G3,G4,G5,G6,G7 gate
```

**產出:** `gate_decisions.json`——每個提案,每個門的判決和理由,倖存的補丁向前;被拒絕的補丁都記錄有原因.

**資料來源:**分佈在各地的門邏輯[`optimization/control_plane.py`](../../src/genie_space_optimizer/optimization/control_plane.py) (`decide_control_plane_acceptance`)和舞臺特有大門[`optimization/stages/`](../../src/genie_space_optimizer/optimization/stages/).

## 第7階段——應用補丁

**普通語言 :**"把倖存的補丁 給候選空間配置。"

**為什麼它存在:**第七階段是唯一一個*寫入*。它也預演一個預選快照,這樣,如果批次後評價失敗,可以回滾。

**產出:**

- `applied_patches.json`——精確的補丁操作應用了這種迭代.
- 新候選人`space_config.json`.
- 使用預切圖`rollback`.

**資料來源:** `proposals_to_patches`和`apply_patch_set`輸入[`optimization/applier.py`](../../src/genie_space_optimizer/optimization/applier.py).

## 第8階段——批次後評價

**普通語言 :**"透過補丁空間重新執行列車基準".

**為什麼它存在:**這就是實驗的測量. 相同的列車基準,相同的計分板,相同的判斷器——只有空間配置改變了,任何計分運動都可以歸因於這個迭代的補丁集.

**產出:**

- `post_patch_scoreboard.json`——滿分牌加每個裁判的三角洲.
- 追蹤每個後標題的ID,並重新附上反饋.

**資料來源:** `run_evaluation`輸入[`optimization/evaluation.py`](../../src/genie_space_optimizer/optimization/evaluation.py),從`_run_lever_loop`.

## 第9階段——接受/撤回

**普通語言 :**"得分是否真的提高了足夠多?如果沒有,就取消。"

**為什麼它存在:**最佳化者的懷疑主義在這裡存在。 接受標準是單一和明確的: 選手後的精確度必須至少比帶載基線高 。`min_gain_pp`。如果它不這樣做,重複就會回滾。

```mermaid
flowchart LR
    PRE[Post-patch<br/>scoreboard] --> CMP{Post-arbiter accuracy<br/>≥ baseline + min_gain_pp?}
    CMP -->|yes| ACC[Accept<br/>+ snapshot LoggedModel]
    CMP -->|no| ROLL[Rollback<br/>via apply_patch_set inverse]
    ACC --> CARRY[Carry new baseline forward]
    ROLL --> CARRY2[Carry prior baseline forward]
```

**產出:** `acceptance_decision.json`有判決,收益(頁 次),和理由; 更新的帶載基線; 記錄模型快照(如果被接受)。

**資料來源:** `decide_acceptance`輸入[`optimization/acceptance_policy.py`](../../src/genie_space_optimizer/optimization/acceptance_policy.py); `rollback`輸入[`optimization/applier.py`](../../src/genie_space_optimizer/optimization/applier.py).

## 第10階段——學習/下一步行動

**普通語言 :**"寫下我們學到的東西 所以接下來的重複更聰明"

**為什麼它存在:**沒有記憶體, 最佳化者會不斷提出同樣的失敗想法。 stage 10 write a**反射條目**未來戰略家的電話能讀懂

**反射條目內容 :**

- 嘗試了分組+槓桿+建議摘要。
- 接受判決和收益。
- 根源,現在應該放在不重試的集合中。
- 戰略家的一篇簡短的自然語言註釋,講述了這是否成功的原因.

**產出:** `reflection_entry.json`附加在執行反射記錄上。

**資料來源:** `_build_reflection_entry`和`_resume_lever_loop`輸入[`optimization/harness.py`](../../src/genie_space_optimizer/optimization/harness.py).

## 第11階段——合同保健

**普通語言 :**"確保執行的捆綁仍然是好的"

**為什麼它存在:**最佳化者的可審計性取決於執行輸出合同——這個結構說"對於每一個迭代,這些JSON檔案存在,它們相互一致地引用,操作員的筆錄同步。”

**產出:** `contract_health.json` — pass/fail每個合同條款;如果任何條款失敗,即使被接受,也標出重複,供經營者審查。

**資料來源:**合同核查人員[`optimization/run_output_contract.py`](../../src/genie_space_optimizer/optimization/run_output_contract.py).

## 一幅圖中的迭代

```mermaid
sequenceDiagram
    participant H as Harness
    participant E as Evaluator
    participant R as RCA
    participant S as Strategist (LLM)
    participant G as Gates
    participant A as Applier
    participant J as Judges
    participant M as MLflow

    H->>E: Stage 1 — pull current scoreboard
    H->>R: Stage 2 — build RCA ledger
    H->>R: Stage 3 — cluster failures
    H->>S: Stage 4 — propose action group
    S-->>H: action group + rationale
    H->>S: Stage 5 — generate proposals
    S-->>H: proposals JSON
    H->>G: Stage 6 — gate proposals
    G-->>H: surviving patch set
    H->>A: Stage 7 — apply patch set
    A-->>H: candidate space_config
    H->>E: Stage 8 — re-evaluate
    E->>J: score with CODE + LLM judges
    J-->>M: log feedback per trace
    E-->>H: post-patch scoreboard
    H->>H: Stage 9 — accept or rollback
    H->>M: Stage 10 — write reflection entry
    H->>M: Stage 11 — contract health check
```

## 補丁生存漏斗

最能解釋“為什麼大多數想法不運貨”的視覺:

```mermaid
flowchart TB
    P[Many proposals] --> CG[Causal grounding]
    CG --> BR[Blast radius]
    BR --> PC[Patch cap]
    PC --> TS[Teaching safety]
    TS --> LF[Leakage firewall]
    LF --> SG[Structural gates]
    SG --> RG[Regression guardrail]
    RG --> AP[Applied patch set]
    AP --> RE[Re-evaluation]
    RE --> AC{Gain ≥ floor?}
    AC -->|yes| ACCEPT[Accept]
    AC -->|no| ROLLB[Rollback]

    classDef many fill:#1e293b,stroke:#475569,color:#e2e8f0
    classDef gate fill:#1e293b,stroke:#f59e0b,color:#fef3c7
    classDef good fill:#064e3b,stroke:#10b981,color:#ecfdf5
    classDef bad fill:#7f1d1d,stroke:#ef4444,color:#fee2e2
    class P many
    class CG,BR,PC,TS,LF,SG,RG gate
    class ACCEPT,AP,RE good
    class ROLLB bad
```

## 偶聯動脈

每個迭代都會在執行輸出捆綁中留下相同的一組命名的文物,使得迭代N與迭代N+1相當.

|階段|藝術|
|-------|---------|
| 1 | `evaluation_state.json` |
| 2 | `rca_ledger.json`, `rca_execution_plan.json` |
| 3 | `clusters.json` |
| 4 | `action_group.json` |
| 5 | `proposals.json` |
| 6 | `gate_decisions.json` |
| 7 | `applied_patches.json`, `space_config_pre.json`, `space_config_post.json` |
| 8 | `post_patch_scoreboard.json`,跟蹤標識|
| 9 | `acceptance_decision.json`,可選日誌模式快照|
| 10 | `reflection_entry.json` |
| 11 | `contract_health.json` |

## 迴圈退出條件

當其中任何一個都是真的時,槓桿迴圈退出 :

- 配置`max_iterations`已經到達。
- 最佳化者的戰略性訊號"不再進行高自信干預".(動作組選擇返回無候選人).
- 連續兩次翻滾,沒有改進(可配置閾值).
- 經營者發放的取消土地。

出口時*上次接受*候選人配置是最後敲定的。如果沒有接受重複,濃縮後的基線將成為候選人。

## 為什麼這個結構值得信任

- **假設依據:**補丁從RCA證據,不是自由形式的想法。
- **爆炸半徑:**每個迭代一個動作組;門蓋每個補丁可以觸控的門.
- **懷疑接受:**被評為"地板"是唯一能"保持"的路
- **可逆轉 :**切入前的快照 讓每一次拒絕都徹底回滾
- **紀念:**反射條目在整個迭代中傳播學習。
- **可審計:**合同健康 核實 的文物包 完好地在每個出口。

## 下一步

- 讀取[05 — 六大最佳化列弗](05-six-optimization-levers.md)看每個槓桿會有什麼變化
- 讀取[07 — MLflow觀察和法官](07-mlflow-observability-and-judges.md)看穿孔的文物和痕跡如何融合
