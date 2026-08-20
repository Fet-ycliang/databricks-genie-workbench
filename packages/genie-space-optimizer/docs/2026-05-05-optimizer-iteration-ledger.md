# 最佳化迭代程式設計器 — 行為硬化週期

> **狀態 :**合併後僅附加分類賬**行為**階段`fix/gso-lossless-contract-replay-gate`和繼承分支機構的兄弟姐妹[`2026-05-02-phase-a-burndown-log.md`](./2026-05-02-phase-a-burndown-log.md): Phase A燒燬修正資產中的結構分類賬;該分類賬燒燬**最佳化行為漏洞**穿過一個越來越真實的...Genie結構路線圖[`2026-05-01-burn-down-to-merge-roadmap.md`](./2026-05-01-burn-down-to-merge-roadmap.md)關閉階段0 – H。 這個分類賬從那裡接收。

## 目標

讓“我們還能讓最佳化者更好嗎?” 單從這個分類賬中回答問題,而不是直覺。每個週期:

1. 命名啟發執行(編號)和那些奔跑的人坐在一起。
2. 列出交叉執行的死後**分組** (重現模式).
3. 一個或多個國家**AG 假設**——打字修正建議,明確RCA引經.
4. 名稱**特性旗(編號)**改變的船在後面。
5. 正式記錄**門**結果(位元組穩定重播+實體三角洲+技能問責).
6. 將一行新增到[編目總表](#ledger-summary-table-append-only).

形狀映象最佳化者自己的`RCA Evidence → Cluster → Action Group → Proposal → Gate → Applied Patch → Eval Result → Learning`架構中,元迴圈的讀法就像一個槓桿-loop迭代。這是有意的:產生可信賴的結構階段的同一學科會產生可信賴的行為週期。

## 業務原則

這些騎在建築頂部RCA- 變更決定/可觀察性合同`2026-05-01-burn-down-to-merge-roadmap.md`。他們專門進行行為迭代的合同Phase H著陸了

1. **多執行體.**第1階段從一個必要的靈感開始(它建立了分類賬)。隨後的每個週期都必須繼續進行**≥2**空格 / 執行前要求向前三角洲。 單執行的“ 贏” 保留在驗屍區; 它們不會移動命案基線 。

2. **一個AG假設 一個週期**一個叢集是一個反覆重複的驗屍模式。 AG假說是一個打入的修正建議,明確針對該叢集。RCA引文:週期MAY瞄準多個AG的船舶**同一組**當修正物自然地分解的時候,(例如,第1迴圈的6個AG分4組)週期MAY NOT將獨立的叢集堆成一個週期——這個週期混淆了歸屬,分類賬行變得無法解釋.

3. **特色旗幟是禁忌紀律.**每個行為改變的船都位於預設關閉的Env-var旗後。**關**用迴圈的旗幟測量 Corpus 三角洲**開啟**如果輪船2旗,每一旗必須有一個孤立的unit/integration測試只練習那面旗幟。

4. **門每迴圈。**有狀態的週期退出`SHIPPED`ưμ㼯A
   - **位元組穩定重播** — `tests/replay/test_lever_loop_replay.py::test_run_replay_airline_real_v1_within_burndown_budget`留在原點`BURNDOWN_BUDGET = 0`所有旗子都關了,每一次任務都要履行
   - **公司三角洲**至少,靈感執行的目標 硬失敗解決了新的真實...Genie懸掛旗幟的試跑;**沒有其他實體發生倒退**。從第2迴圈開始,“公司”表示 \\ 2 空格。
   - **技能問責制**- 此`gso-postmortem` / `gso-lever-loop-run-analysis`技能必須表面顯示週期所相依的每個打入的標記。如果需要原始標記,那就是技能錯誤;相應的技能改進計劃船**在此之前**最佳化週期結束。

5. **停止發射訊號。**在開啟新迴圈前暫停, 如果其中任何迴圈屬實 :
   - 死後開始建議一個在前一個週期中已經嘗試並被拒絕的修正裝置.
   - 建議跨越“深度門檻”(例如,"重寫戰略家")屬於新的路線圖,而不是行為迴圈。
   - `BURNDOWN_BUDGET`升旗失敗了
   - Corpus delta是扁平的或混合的,跨越連續的3個週期——該體積已經飽和,需要一個新的體積在新的空間執行。

6. **編目條目僅為附件 。**週期行之後從未編輯`SHIPPED` / `REVERTED`。錯誤透過後續週期加以糾正,該週期將上一個週期的行命名並解釋更正。

## 迴圈模板

每個週期在`## Cycles`使用此精確形狀(複製版鍋爐板[`## Appendix — Cycle template (boilerplate)`](#appendix--cycle-template-boilerplate)).

### 第1節:公司執行

| `opt_run_id` | Genie Space |域名|基線%|最終百分比|目標QID(編號) |終止時難倒QID|死後路徑|
|---|---|---|---|---|---|---|---|

### 第2節:屍檢分組——重複的調查結果

|叢集標識|圖案|執行(編號)它出現在|階段/`decision_type` |失敗的桶|技術,它浮出水面|
|---|---|---|---|---|---|

叢集標識使用窗體`C-<cycle>-<letter>`因此可以毫不含糊地引用一個結論(例如,`C-1-A`, `C-2-B`).

### 第3節:AG假設(對)

每個AG,一個柵欄區塊:

```text
AG-<cycle>-<letter>: <name>
  Cluster: C-<cycle>-<letter>
  RCA: <one sentence linking observed effect → root cause>
  Causal target: <stage / file / function being changed>
  Expected effect: <which corpus run, which QID(s), which observable>
  Negative-space: <what must NOT regress; specify the flags-off baseline>
  Feature flag: GSO_<NAME>
  Plan ref: <link to the implementation plan doc + task letter>
```

### 第4節:本週期採用的特色旗幟

|旗幟|預設|觸控|孤立試驗|
|---|---|---|---|

### 第5節:大門結果

|門|狀態|證據|
|---|---|---|

所需行數 :
- 位元組穩定重播(取消旗幟)
- 公司三角洲(懸掛旗幟)
- 技能問責制——週期所相依的每打字標記/技能更新計劃一行。

### 第6節:決定

`SHIPPED` (旗幟翻轉, 分類賬行已定稿) / `HOLD` (密碼落地了,但旗子在等待更多炸彈) / `REVERTED` (週期中止; N+1 週期的旗幟腳手架保留).

### 第7節:下一個週期的種子

死後開啟的星系群NOT獲得此週期的修正, 並帶有其預計的下一個 AG 。 格式 :

```text
C-<cycle>-<letter> (seed): <pattern>
  Run(s) observed: <opt_run_id list>
  Hypothesis for next cycle: <one sentence>
  Blocking on: <"≥2 corpus runs" / "skill update X" / "depth threshold review">
```

## 編目總表(僅限附件)

|週期|日期|啟發執行(編號) |分組(編號) |AG 假設(對) |旗幟(編號) |計劃|之前的皮膚|之後的塊形|狀態||
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2026-05-05 | `0ade1a99-9406-4a68-a3bc-8c77be78edcb` |C-1-A、C-1-B、C-1-C、C-1-D|AG1-A − AG-1-F| `GSO_TARGET_AWARE_ACCEPTANCE`, `GSO_NO_CAUSAL_APPLYABLE_HALT`, `GSO_BUCKET_DRIVEN_AG_SELECTION`, `GSO_RCA_AWARE_PATCH_CAP`, `GSO_LEVER_AWARE_BLAST_RADIUS` | [`2026-05-05-optimizer-control-plane-plan.md`](./2026-05-05-optimizer-control-plane-plan.md) |航空公司 87.5% 基線=91.7% 最終|87.5%=100.0%的航空公司進行復試`993610879088298` (第2個週期) | SHIPPED |迴圈一旗傳入迴圈二 Corpus三角洲`2afb0be2`. **2026-05-04 審計.(執行`833969815458299`):**AG-1-F級`materialize_diagnostic_ag`不發出一個`diagnostic_ag`T3 時的幹線旅行事件(週期5) RCA- 採用regen路徑;gs_021錯誤分類為`terminal_unactionable`關閉[第六週期F-7](./2026-05-04-cycle-6-shipped-code-defect-sweep-plan.md). |
| 2 | 2026-05-04 | `2afb0be2-88b6-4832-99aa-c7e78fbc90f7` (初始嘗試`1002162264479628`); 在重試中確認`993610879088298` |C-2-A、C-2-B、C-2-D|AG-2-A − AG-2-D| `GSO_INTRA_AG_PROPOSAL_DEDUP`, `GSO_SHARED_CAUSE_BLAST_RADIUS`, `GSO_DOA_SELECTED_PROPOSAL_SIGNATURE`, `GSO_QUESTION_SHAPE_LEVER_PREFERENCE` | [`2026-05-04-cycle-2-optimizer-improvement-plan.md`](./2026-05-04-cycle-2-optimizer-improvement-plan.md) |航空公司 87.5%(初步嘗試:0項接受,5項) |航空公司: 87.5% — 95.8%(第1號) → 100.0% (斜體 2), `thresholds_met=true`5次重複中的2次,0次回滾(重試嘗試`993610879088298`) | SHIPPED |Corpus delta of +12.5pp on a one space; "%2"的週期紀律規則是**部分滿意**——第二套程式執行在不同的空間上是公開後續.P2 (第3週期)更正DOA脫落非注射性 浮出這個執行的Ister-1庫存。**2026-05-04 審計.(執行`833969815458299`):**所有四個機制均經核實已運出並有效;不需要第6輪工作。|
| 3 | 2026-05-04 | `2423b960-16e8-41d4-a0cb-74c563378e05` |C-3-A,C-3-B,C-3-C,C-3-D,C-3-E| P1, P2, P3, P4, P6 | `GSO_REGRESSION_DEBT_INVARIANT`, `GSO_LEVER_QUALIFIED_PATCH_IDS`, `GSO_FORCE_STRUCTURAL_SYNTHESIS_ON_LEVER5_DROP` (P4 + P6只能觀察,沒有旗幟) | [`2026-05-04-evidence-bundle-attempt-aware-plan.md`](./2026-05-04-evidence-bundle-attempt-aware-plan.md), [`2026-05-04-regression-debt-accounting-completeness-plan.md`](./2026-05-04-regression-debt-accounting-completeness-plan.md), [`2026-05-04-patch-identity-normalization-plan.md`](./2026-05-04-patch-identity-normalization-plan.md), [`2026-05-04-typed-proposal-failure-outcomes-plan.md`](./2026-05-04-typed-proposal-failure-outcomes-plan.md), [`2026-05-04-question-shape-structural-synthesis-plan.md`](./2026-05-04-question-shape-structural-synthesis-plan.md) |7 現在89.5% — 89.5%(5次提速,0次接受) | P6 + P1 + P2 SHIPPED (承諾`7db2d0f`–`c9ef938`). P3 + P4還在PLANNED. | PARTIALLY SHIPPED | P6, P1, P22026-05-04晚間陸地.P4是一種可觀察性P3可衡量的;P3是結構合成變化。`2afb0be2`重試成功**無** P3這樣P3現在是更強壯的軍團控制桿 而不是航空公司的正確門**2026-05-04 審計.(執行`833969815458299`):** P2正常化尚未完成——`proposal_generated`裁決記錄仍然裸露`proposal_id` (例如三個不同的P001橫跨補丁L1/L5/L6乘數 1)鍵。[第六週期F-4](./2026-05-04-cycle-6-shipped-code-defect-sweep-plan.md). |
| 4 | 2026-05-04 | `2afb0be2-88b6-4832-99aa-c7e78fbc90f7`重試嘗試`993610879088298` (成功後合同缺口) |C-4-A級(成功AG的行程侵犯)(終端- 成功記錄) |第4-A條(接受-AG過渡的行程合同)(終端- 成功記錄) | (沒有行為旗幟——都是observability/contract修補) | [`2026-05-04-journey-validation-successful-ag-plan.md`](./2026-05-04-journey-validation-successful-ag-plan.md), [`2026-05-04-terminal-success-transcript-override-plan.md`](./2026-05-04-terminal-success-transcript-override-plan.md) |航空公司重試:12次旅行 1,8次旅行 2次旅行 2次旅行記錄仍為姓名`gs_009`作為`rca_ungrounded`之後`AG2`修好它了 修好它了 修好它了 修好它了|N1 承諾`688ef11` + `9b4ebb8`; N2 承諾`cbe13a7` + `6349441`; 5 + 4 新單元測試 + 1 交叉投影迴歸測試透過; 重播位元組穩定; 航空修正活Regen + 技能重播針對`2afb0be2`推遲到操作員處理的證據| SHIPPED-PENDING-CORPUS |兩種發現都走在成功道路上:最佳化器達到了100%,但驗屍質量產出仍然很吵。 每個計劃都是獨立運送的;兩者都是可觀察的。(沒有行為標誌)實時航空修正裝置再生 + 技術驗證`2afb0be2`翻轉狀態到SHIPPED. **2026-05-04 審計.(執行`833969815458299`):**N1 製片方連續退出`soft_signal`幹線事件確實發生了NOT陸地——18次旅行中的13次是重複的軟訊號幹線。`_derive_terminal_success`上游微小回歸`{}`因為沒有`QID_RESOLUTION.RESOLVED`記錄在patch eval後發射。[6期F-5+F-3](./2026-05-04-cycle-6-shipped-code-defect-sweep-plan.md). |
| 5 | 2026-05-04 | `2423b960-16e8-41d4-a0cb-74c563378e05`嘗試`587549760880226` (MERGE_GATE_GAP),經嘗試確認`833969815458299` (READY_TO_MERGE合同缺口) |C-5-A級(預算消耗)(戰略反饋)(診斷-AGRCA再生)(接受理由顆粒性)(軟叢集漂移恢復)(修復- 執行部件上下文保護) |T1 − T6 電話(程序松硬化) | `GSO_PRODUCTIVE_ITERATION_BUDGET`, `GSO_CAUSAL_DROP_FEEDBACK_TO_STRATEGIST`, `GSO_DIAGNOSTIC_AG_RCA_REGEN` (T4 - T6 電話observability/reliability沒有旗幟) | [`2026-05-04-cycle-5-process-spine-plan.md`](./2026-05-04-cycle-5-process-spine-plan.md) |7 現在89.47%(嘗試`587549760880226`:0接受,5升,結構滴滴滴滴滴滴滴滴滴滴滴滴滴滴滴滴滴滴滴滴滴滴滴滴滴滴滴滴滴滴滴滴滴滴滴滴滴滴滴滴滴滴滴滴:3+4) |7now 89.47% – 100.0% 在一次嘗試中接受重複`833969815458299`; `thresholds_met=true`; 已核實的控制流程路徑已運出| PARTIALLY SHIPPED |所有6項任務都落地程式碼;T2/T4/T6已核實已發運且有效。**2026-05-04 審計.(執行`833969815458299`):**T1 發射現場的失能性 -`iteration_budget_consumed` × 2, `soft_cluster_drift_recovered` × 2, `rca_regeneration_triggered` × 2, `rca_regeneration_exhausted`× 2 在同一迭代中。 T3`_regenerate_rca_for_cluster`天體隨即返回`attempted_evidence_sources=[]` (幫助器有線但身體為空)T3沒有發出`diagnostic_ag`幹線旅行活動,所以終端狀態分類RCA- 窮盡的硬qid是錯的。[F-1、F-2、F-7週期](./2026-05-04-cycle-6-shipped-code-defect-sweep-plan.md). |
| 6 | 2026-05-04 | `2423b960-16e8-41d4-a0cb-74c563378e05`嘗試`833969815458299` (READY_TO_MERGE合同缺口) |C-6-A級(迴圈5發射場重複)(迴圈 5 T3 助推器)(郵件後缺失QID_RESOLUTION發射)(P2 `proposal_generated`正常化差距)(N1 生產商端幹線脫落缺口)(Phase H捆綁硬化: 摺疊錯誤 + 躺式顯示 + 單位刻度)(T3 丟失`diagnostic_ag`樹幹發射+分類器規格不足——gs_021大小寫) |(單位:千美元)(缺陷修正; 無行為標記) | (無 —— 缺陷掃描,所有改變船 在現有旗幟瞄準鏡後或純粹可觀察) | [`2026-05-04-cycle-6-shipped-code-defect-sweep-plan.md`](./2026-05-04-cycle-6-shipped-code-defect-sweep-plan.md) |7 現在89.47% — 100.0%(已經匯合到`833969815458299`; 缺陷修正不更改最佳化結果) |預測的端點站成功率,旅行違規次數從18                                                                                                                    manifest.missing_pieces準確,gs_021類別`hard_failure_unresolved`,不重複發射,正確列印基線精度|內FLIGHT |審計執行情況`833969815458299`每一個1 -5迴圈計劃都有程式碼 但有五個計劃(週期5T1/T3/T5, P2, N1, N2 鍵)第6階段是目標明確的掃蕩——7個外科手術(~30–80 LOC每個), TDD- 有紀律,位元組穩定。gs_021分類查詢: 使用者`clustered → soft_signal`假設被證據所否定(gs_021沒有soft_signal此執行中的幹線事件);真正的缺陷是相鄰的`diagnostic_ag`樹幹米缺口為F-7。|
| 7 | 2026-05-04 | `2afb0be2-88b6-4832-99aa-c7e78fbc90f7` (差異源嘗試`596465849524605`); 修正示例嘗試`993610879088298` |C-7-A級(Lever-6 覆蓋差距SQL-形狀RCA) |第7-A條(`_should_force_lever6_proposal`上游 +`_force_lever6_proposal_for_ag`幫助連線到`harness.py`緊接著P3強迫結構合成區塊) | `GSO_REQUIRE_LEVER6_FOR_SQL_SHAPE_RCA` (預設關閉; 翻轉預設值後計量) | [`2026-05-04-cycle-7-lever-6-coverage-sql-shape-plan.md`](./2026-05-04-cycle-7-lever-6-coverage-sql-shape-plan.md) |航空公司`596465849524605`: 87.5% → 95.8% (5次,1次被錄取`gs_009 missing_filter`難於終止) |航空目標:100%的航站樓在新的濃縮後執行時懸掛國旗;`gs_009`強制L6候選人解決(與`993610879088298`軌跡) |內FLIGHT |程式碼 Lands flag- off 獨立於第 6 迴圈驗證。 第 6 迴圈必須在第 7 迴圈的旗幟翻轉之前進行驗證,以便生物體測量不受第 6 迴圈缺陷的汙染。`BURNDOWN_BUDGET=0`T4就是這行|

## 迴圈

(迴圈條目按時間序列排列如下。[迴圈模板](#cycle-template).)

### 週期1 - 2026-05-05——控制飛機從`0ade1a99`

**靈感:** [`docs/runid_analysis/0ade1a99-9406-4a68-a3bc-8c77be78edcb/postmortem.md`](./runid_analysis/0ade1a99-9406-4a68-a3bc-8c77be78edcb/postmortem.md)在航空公司的空間上執行的試跑結束於`91.7%` (基線`87.5%`),在閾值以下停滯。最佳化器在重複 3 上接受了非目標修正 AG(`AG_COVERAGE_H003`, `target_fixed_qids: none`),然後將迭代 4-5 用於寬摺疊補丁(`add_join_spec`, `update_instruction_section`)實際最高比率=95.8%`gs_009`和`gs_024`失敗是因果-patch-可達的,但因四個控制飛機缺口和AG選擇中缺少桶反饋而受阻.

**實施計劃:** [`2026-05-05-optimizer-control-plane-plan.md`](./2026-05-05-optimizer-control-plane-plan.md). 任務 0 ~ G; 5 個預設的功能標記腳手架; 門翻是該計劃的任務 G 。

**公司紀律說明:**第1輪執行在一個空格上(航空公司)。這是可以接受的週期,因為*建立分類賬*它明確記錄了一元,所以第二迴圈可以堅持到二元.

#### 第1節:公司執行

| `opt_run_id` | Genie Space |域名|基線%|最終百分比|目標QID(編號) |終止時難倒QID|死後路徑|
|---|---|---|---|---|---|---|---|
| `0ade1a99-9406-4a68-a3bc-8c77be78edcb` | `01f143dfbeec15a3a0e87ced8662f4ed` | `airline_ticketing_and_fare_analysis` | 87.5% | 91.7% | `gs_009`, `gs_024` | `gs_009`, `gs_024` (兩者均未解決) | [`runid_analysis/0ade1a99-9406-4a68-a3bc-8c77be78edcb/postmortem.md`](./runid_analysis/0ade1a99-9406-4a68-a3bc-8c77be78edcb/postmortem.md) |

#### 第2節:屍體集中

|叢集標識|圖案|執行(編號)它出現在|階段/`decision_type` |失敗的桶|技術,它浮出水面|
|---|---|---|---|---|---|
| `C-1-A` |接受關於全球準確性改進的有針對性的援助小組`target_fixed_qids`為空AND閾值仍未達到(3號`AG_COVERAGE_H003`)條形文字`ACCEPTANCE_TARGET_BLIND`例項。| `0ade1a99` | `acceptance_decision` / `ACCEPTANCE_DECIDED` | `APPLY_OR_ROLLBACK_GAP` | `gso-postmortem` (與`target_still_hard_qids`計劃2縮小了衍生差距——見第5節). |
| `C-1-B` |戰略+建議階段`add_join_spec`當補丁RCA命名特定的因果機制(`top_10_logic`, `unrequested_filter`)。實際因果補丁型別由`blast_radius`因為各槓桿型別的分級門檻是統一的。| `0ade1a99` (標註 3+5) | `proposal_generation` / `safety_gates` (`PROPOSAL_GENERATED`, `GATE_DECISION reason=blast_radius`) | `GATE_OR_CAP_GAP` | `gso-postmortem` |
| `C-1-C` |診斷分析組(`STRATEGIST COVERAGE GAP`與`rca_cards_present=false`)繞過RCA後期的迭代適用其`rca_id`永沒有被禁足,而禁足的門,`rca_ungrounded`農業總公司繼續消耗預算。| `0ade1a99` (提子 1, 4, 5) | `action_group_selection` / `proposal_generation` | `RCA_GAP` | `gso-postmortem` |
| `C-1-D` |失敗的桶只在死後計算。 策略家的下一個輸入 AG 選擇不會消耗先前的重複`FailureBucket`每磅,所以一個`EVIDENCE_GAP`QID不斷消耗提案預算,而不是用於收集證據。根據內線故障排除指南,發現的值最高。| `0ade1a99` (提子 4-5) | `action_group_selection` | `RCA_GAP` / `TARGETING_GAP` | `gso-postmortem` |

#### 第3節:特設小組假設

```text
AG-1-A: Target-aware acceptance
  Cluster: C-1-A
  RCA: control plane accepts on global accuracy delta without checking that the AG fixed any target QID below threshold.
  Causal target: stages/acceptance.py:decide → control_plane.py:decide_control_plane_acceptance (add thresholds_met + target_qids/target_fixed_qids inputs).
  Expected effect: iter 3 of 0ade1a99 would NOT accept AG_COVERAGE_H003; loop continues searching for a causal fix to gs_009.
  Negative-space: when thresholds_met=true, behavior is unchanged (terminating accept still allowed). Flags-off byte-stable replay holds.
  Feature flag: GSO_TARGET_AWARE_ACCEPTANCE
  Plan ref: 2026-05-05-optimizer-control-plane-plan.md Task A.

AG-1-B: NO_CAUSAL_APPLYABLE outcome
  Cluster: C-1-B
  RCA: when blast_radius drops the only causal patch, the strategist falls through to broad fallback patches that lack RCA grounding.
  Causal target: stages/proposals.py:_filter_to_causal_applyable_proposals (new) — emit NO_CAUSAL_APPLYABLE outcome on the AG instead of proceeding with non-causal patches.
  Expected effect: iter 3 / iter 5 of 0ade1a99 halt the AG with NO_CAUSAL_APPLYABLE instead of applying broad join-spec patches; strategist recovery is invoked.
  Negative-space: when ≥1 causal patch survives the gates, behavior is unchanged.
  Feature flag: GSO_NO_CAUSAL_APPLYABLE_HALT
  Plan ref: 2026-05-05-optimizer-control-plane-plan.md Task B.

AG-1-C: Bucket-driven AG selection
  Cluster: C-1-D
  RCA: failure buckets are post-hoc only; strategist re-emits same-class AGs even when the prior iteration's bucket was EVIDENCE_GAP / RCA_GAP.
  Causal target: stages/action_groups.py:select (new prior_buckets_by_qid input).
  Expected effect: iter 4 / iter 5 of 0ade1a99 route gs_024 to an evidence-gathering AG before re-attempting a patch.
  Negative-space: when prior_buckets_by_qid is empty (cycle 0 of a fresh run), behavior is unchanged.
  Feature flag: GSO_BUCKET_DRIVEN_AG_SELECTION
  Plan ref: 2026-05-05-optimizer-control-plane-plan.md Task C.

AG-1-D: RCA-aware patch_cap ranking
  Cluster: C-1-B
  RCA: patch_cap selects by relevance score regardless of whether the patch is causally aligned with the RCA root_cause.
  Causal target: optimization/patch_selection.py (new RCA-aware ranking) + stages/proposals.py:select_target_aware_causal_patch_cap.
  Expected effect: iter 3 of 0ade1a99 ranks the SQL-shape causal patch above the broad add_join_spec patches at the cap stage.
  Negative-space: ties resolved by existing tie-break order; non-RCA-eligible patches still emitted when the AG carries no rca_id.
  Feature flag: GSO_RCA_AWARE_PATCH_CAP
  Plan ref: 2026-05-05-optimizer-control-plane-plan.md Task D.

AG-1-E: Lever-aware blast-radius gradation
  Cluster: C-1-B
  RCA: blast_radius uses one threshold for all lever types; non-semantic levers (instruction edits, name normalisation) are dropped at the same dependent-coverage threshold as semantic levers (join spec changes).
  Causal target: optimization/proposal_grounding.py:patch_blast_radius_is_safe (gradate by lever_type).
  Expected effect: causal SQL-shape snippets in iter 3 / iter 5 of 0ade1a99 survive blast_radius instead of being dropped under high_collateral_risk_flagged.
  Negative-space: semantic levers retain the conservative threshold; existing high-collateral semantic patches still drop.
  Feature flag: GSO_LEVER_AWARE_BLAST_RADIUS
  Plan ref: 2026-05-05-optimizer-control-plane-plan.md Task E.

AG-1-F: Diagnostic-AG RCA inheritance
  Cluster: C-1-C
  RCA: diagnostic AGs (coverage-gap buffered) generate proposals without an inherited rca_id, so the groundedness gate drops them as rca_ungrounded.
  Causal target: stages/action_groups.py:materialize_diagnostic_ag (stamp rca_id from cluster) + stages/proposals.py (proposal RCA inheritance).
  Expected effect: iters 1/4/5 diagnostic AGs no longer produce ungrounded proposals; the groundedness gate accepts them or drops them with a more specific reason_code.
  Negative-space: when no parent cluster RCA exists, the diagnostic AG falls back to current behavior with an explicit reason_code (ungrounded_no_parent_rca) rather than silent ungroundedness.
  Feature flag: coupled with GSO_BUCKET_DRIVEN_AG_SELECTION (the control-plane plan Task F intentionally couples these because the bucket signal informs which diagnostic AG to materialize). Document the coupling in any future split.
  Plan ref: 2026-05-05-optimizer-control-plane-plan.md Task F.
```

#### 第4節:本週期採用的特色旗幟

|旗幟|預設|觸控|孤立試驗|
|---|---|---|---|
| `GSO_TARGET_AWARE_ACCEPTANCE` |關| `optimization/control_plane.py:decide_control_plane_acceptance`, `optimization/stages/acceptance.py:decide` | `tests/unit/test_control_plane_target_aware.py` |
| `GSO_NO_CAUSAL_APPLYABLE_HALT` |關| `optimization/stages/proposals.py:_filter_to_causal_applyable_proposals` | `tests/unit/test_proposals_no_causal_applyable.py` |
| `GSO_BUCKET_DRIVEN_AG_SELECTION` |關| `optimization/stages/action_groups.py:select`, `optimization/stages/action_groups.py:materialize_diagnostic_ag` | `tests/unit/test_action_groups_bucket_feedback.py`, `tests/unit/test_proposals_rca_inherit.py` |
| `GSO_RCA_AWARE_PATCH_CAP` |關| `optimization/patch_selection.py` (新設), `optimization/stages/proposals.py:select_target_aware_causal_patch_cap` | `tests/unit/test_proposals_rca_inherit.py` |
| `GSO_LEVER_AWARE_BLAST_RADIUS` |關| `optimization/proposal_grounding.py:patch_blast_radius_is_safe` | `tests/unit/test_blast_radius_lever_aware.py` |

端對端(所有旗幟都開啟): `tests/integration/test_optimizer_flags_end_to_end.py`.

#### 第5節:大門結果

|門|狀態|證據|
|---|---|---|
|位元組穩定重播(取消旗幟) | TBD每項任務——必須堅持執行計劃的每一項承諾| `pytest packages/genie-space-optimizer/tests/replay/test_lever_loop_replay.py::test_run_replay_airline_real_v1_within_burndown_budget -xvs`是每個計劃任務結束時的迴歸軌道。`BURNDOWN_BUDGET = 0`從未被這個迴圈提升。|
|公司三角洲(懸掛旗幟, 單間) | TBD在任務 G 關閉|在任務G翻轉旗子後, 一個新鮮的航空試跑。 預期可觀測到: 3號航班執行NOT接受AG_COVERAGE_H003; 迴圈或解決`gs_009`透過因果補丁 OR 終止 AG 以`NO_CAUSAL_APPLYABLE`以及戰略恢復的路線`gs_024`遵循同樣的模式。|
|技能問責制——`ACCEPTANCE_TARGET_BLIND` | GAP關閉[`2026-05-05-skills-and-stdout-parser-plan.md`](./2026-05-05-skills-and-stdout-parser-plan.md)計劃2 任務A|計劃2 任務A的“`target_still_hard_qids`" 小節縮小了差距:解析器生成目標仍堅硬的QID,用於ACCEPTED迭代從`AG.target_qids − target_fixed_qids` (例項 =`0ade1a99`3號`AG_COVERAGE_H003`)。沒有這個,分析技能檢查就永遠無法對迴圈本身的犬類例子開火。|
|技能問責制——抽水| GAP關閉[`2026-05-05-run-output-contract-stdout-flush-plan.md`](./2026-05-05-run-output-contract-stdout-flush-plan.md)計劃3|3號計劃列印出Phase H作為筆記本的最後一步 並轉換沉默`gso_postmortem_bundle`組裝失敗成響`GSO_BUNDLE_ASSEMBLY_FAILED_V1`標記,所以未來的迴圈-1式的屍檢不需要操作員透過`databricks jobs export-run`. |

#### 第6節:決定

**週期 1 狀態: INFLIGHT.**更新至`SHIPPED`在控制飛機計劃任務G翻轉旗子後,航空公司試跑執行產生不倒退修正裝置,計劃2+3(技能問責制)合併。更新到`REVERTED`如果命題三角形退縮 或任何位元組穩定重放門失敗。

#### 第7節:下一個週期的種子

```text
C-1-E (seed): Strategist single-AG-per-iteration emission (STRATEGIST COVERAGE GAP repeats every iteration of 0ade1a99).
  Run(s) observed: 0ade1a99 (iters 1, 3, 4, 5)
  Hypothesis for next cycle: lift the slate cap so the strategist can emit ≥2 AGs per iteration when independent clusters exist; gate by BUDGET_PER_ITERATION and content-fingerprint dedup.
  Blocking on: ≥2 corpus runs (need a second space where the same pattern surfaces before promoting from seed to AG).
```

```text
C-1-F (seed): Journey-validation violations (21 across 9 QIDs in iter 3 of 0ade1a99) do not affect acceptance.
  Run(s) observed: 0ade1a99 (iter 3)
  Hypothesis for next cycle: feed journey_validation.is_valid into the acceptance gate; reject acceptance when validation violations exceed a typed budget.
  Blocking on: ≥2 corpus runs; depth review (this changes the canonical acceptance contract — confirm in roadmap before promoting).
```

## 附錄-週期模板(鍋爐板)

貼上此塊以啟動新週期。 替換`<cycle>`與週期編號,填充日期和執行ID,並保持章節標題的準確寫法,以便內容表主播保持穩定。

```markdown
### Cycle <cycle> — YYYY-MM-DD — <one-line summary>

**Inspiration:** [`docs/runid_analysis/<opt_run_id>/postmortem.md`](./runid_analysis/<opt_run_id>/postmortem.md). <one paragraph: what the run produced, where it stalled, what the practical ceiling is, why this cycle exists>.

**Implementation plan:** [`<YYYY-MM-DD-cycle-N-...>.md`](./<YYYY-MM-DD-cycle-N-...>.md).

**Corpus discipline note:** <"Corpus-of-N (N spaces) — meets the ≥2-run rule." OR "Corpus-of-one — only acceptable for Cycle 1, which establishes the ledger.">

#### Section 1: Corpus runs

| `opt_run_id` | Genie Space | Domain | Baseline % | Final % | Target QID(s) | Hard-fail QIDs at termination | Postmortem path |
|---|---|---|---|---|---|---|---|
| ... | ... | ... | ... | ... | ... | ... | `runid_analysis/<id>/postmortem.md` |

#### Section 2: Postmortem clustering

| Cluster ID | Pattern | Run(s) | Stage / `decision_type` | Failure bucket | Skill that surfaced it |
|---|---|---|---|---|---|
| `C-<cycle>-A` | ... | ... | ... | ... | ... |

#### Section 3: AG hypotheses

(One fenced block per AG, using the format from `Section 3: AG hypothesis(es)` in the cycle template.)

#### Section 4: Feature flags introduced this cycle

| Flag | Default | Touches | Isolated test |
|---|---|---|---|
| `GSO_<NAME>` | off | `path/to/file.py:fn_name` | `tests/unit/test_<flag>.py::test_<...>` |

End-to-end (all flags on): `tests/integration/test_<cycle>_flags_end_to_end.py`.

#### Section 5: Gate results

| Gate | Status | Evidence |
|---|---|---|
| Byte-stable replay (flags off) | TBD / PASS / FAIL | `pytest tests/replay/test_run_replay_airline_real_v1_within_burndown_budget` — exit + budget value |
| Corpus delta (flags on) | TBD / PASS / HOLD / REGRESS | per-run before/after table linked from postmortems |
| Skill accountability — `<MARKER_NAME>` | PASS / GAP closed by `<plan-ref>` | `<one-line evidence>` |

#### Section 6: Decision

**Cycle <cycle> status: <IN FLIGHT / SHIPPED / HOLD / REVERTED>.** <one paragraph: what landed, what didn't, what the corpus delta says>.

#### Section 7: Seeds for next cycle

```text
C - 我們...<cycle>-<letter> (種子): <pattern>
執行(編號)觀察到:<opt_run_id list>
下一個週期的假設:<one sentence>
遮蔽在 :<"≥2 corpus runs" / "skill update X" / "depth threshold review">
```
```

醫生的結束。

---

## 第2輪——建議生存和安全門加固

#### 第1節:啟發執行

|執行 ID|空間|結果||
|---|---|---|---|
| `2afb0be2-88b6-4832-99aa-c7e78fbc90f7` |航空公司(現在7點) |87.5% = 87.5%,5個週期內0個接受的農業總公司|一次執行基線週期等待第二次執行|

#### 第2節:屍檢群

1. **AG內體與不匹配重複`patch_type`** (1號和3號) — `AG_DECOMPOSED_H001`提出了三項提案,其案文與下文案文相同。`lever=5 rewrite_instruction`, `lever=6 add_sql_snippet_filter`,以及`lever=6 add_sql_snippet_filter`; 今天的電話content_fingerprint包含patch_type所以交叉射擊 關閉他們。
2. **被歸類為附帶風險的共有原因硬故障** (第1號P0012號,3號P001#1) — `gs_003`自己很難`H002`,但爆破射線 把它當作一個透過相依 並扔下一個補丁 可以解開兩者`gs_024`和`gs_003`.
3. **空的應用標記DOA允許重試的簽名** (3號/5號) — `AG_COVERAGE_H001`執行時在兩次迭代中都有相同的建議; 爆炸射線投下每個補丁, 所以應用標記DOA簽名崩潰為`()`和`_record_dead_on_arrival_signature`故意跳過錄音,允許進行逐字記錄。
4. **繞向全空間槓桿的單個問題組 6** (斜體 2`AG_COVERAGE_H003`) — `gs_009` (上 N 崩潰)有個`lever=6 add_sql_snippet_expression`觸控空間中每個頂N查詢的補丁; 爆炸射線正確掉了它, 但每個問題的補丁從未實現 。

#### 第3節:AG假設

如果外部目標qid本身是目前作為共同原因的受益方的硬路線(任務2), DOA取消選定提案上的關鍵(任務3),AG內部重複崩潰(任務1),而單問題形狀 RCAs 更喜歡每問題槓桿(任務4),然後是一個7Now/airline執行`H001`+`H002`共享 a`tkt_payment`濾波因應匯合為 3 迭代 。

#### 第4節:特色旗幟

|旗幟|預設|禁用|
|---|---|---|
| `GSO_INTRA_AG_PROPOSAL_DEDUP` |開啟| `=0` |
| `GSO_SHARED_CAUSE_BLAST_RADIUS` |開啟| `=0` |
| `GSO_DOA_SELECTED_PROPOSAL_SIGNATURE` |開啟| `=0` |
| `GSO_QUESTION_SHAPE_LEVER_PREFERENCE` |開啟| `=0` |

#### 第5節:大門結果

|門|結果|證據|
|---|---|---|
|位元組穩定重播(取消旗幟) | PASS | `pytest tests/replay/test_phase_f_h_wireup_byte_stable.py`在每次犯罪後|
|全單位+整合掃描| PASSmodulo 2 已知存在|3306透過;與以往週期相同的2個先前存在的故障|
|公司三角洲(懸掛旗幟) | TBD- 正在重審|僅基線;等待航空公司重新執行+至少增加一個空間|

#### 第6節:決定

**第2輪狀態: INFLIGHT.**所有四個標註的修補都登陸了, 並覆蓋了全部單位測試。 在每個任務中都保留了重玩位元組穩定度。 門結果行被遮蔽在航空器重執行上, 外加一個空格 。FLIGHT.

**後續更正:**第3輪執行[`2423b960`](runid_analysis/2423b960-16e8-41d4-a0cb-74c563378e05/postmortem.md)證據顯示AG_DECOMPOSED_H001因為CAP RECONCILIATION列印`P001#1, P001#2, P001#2`- 不同槓桿下的兩個不同的補丁(Lever-1列同義詞和Lever-5指令節)共享相同的擴充套件的 ID 。 這使得迴圈 2 任務 3's`_compute_selected_proposal_signature`在交叉式碰撞上無注入性,靜靜地將不同的補丁混為一談DOA破解分類賬 修復是**第3階段計劃P2** ([`2026-05-04-patch-identity-normalization-plan.md`](./2026-05-04-patch-identity-normalization-plan.md))將擴充套件的 id 格式量化為`L{lever}:{parent_id}#{child_index}` (譬如說.`L1:P001#2`數字`L5:P001#2`)迴圈 2 程式重新執行**MUST**等待到P2船舶;否則,實體-德爾塔門測量非注入體的行為DOA分類賬和結果無法解釋。

#### 第7節:下一個週期的種子

```text
C-2-A (seed): postmortem rollback-class miscategorization
  Run(s) observed: 2afb0be2-88b6-4832-99aa-c7e78fbc90f7
  Hypothesis for next cycle: gso-postmortem skill conflates content-regression with insufficient_gain — separate skill plan, not an optimizer gap
  Blocking on: gso-postmortem skill plan + one corpus rerun

C-2-B (seed): F3 strategist coverage gaps with missing RCA cards
  Run(s) observed: 2afb0be2-88b6-4832-99aa-c7e78fbc90f7
  Hypothesis for next cycle: Cycle 1's bucket_driven_ag_selection + no_causal_applyable_halt should already cover this; re-evaluate after Tasks 1-4 corpus re-run
  Blocking on: airline corpus re-run on Cycle-2 flags-on path
```

### 週期3 - 2026-05-04 - 真實狀態和因果關係世代`2423b960`

**靈感:** [`docs/runid_analysis/2423b960-16e8-41d4-a0cb-74c563378e05/postmortem.md`](./runid_analysis/2423b960-16e8-41d4-a0cb-74c563378e05/postmortem.md). 7Now-交付-分析在太空執行`01f128aea2c210559cffb663d9c58282`在成功重試前, 有四次槓桿啟動嘗試失敗 : 2x`soft-cluster currency drift` (本分行前期確定的說法)和 2x 資料`get_run_context: run_id_widget is required`成功嘗試以89.47%的速度用完5次重複,零接受的行動小組。AG1退縮了兩個齊頭並滾回。 分解是接受的上游: 交叉摺疊的補丁式碰撞, 軟的 硬的迴歸 核算 默默的計算錯誤`gs_001`,槓桿-5結構閘門SQL- 形狀RCAs(`gs_021 missing_filter`)沒有合成回落,iter-3/iter-4排放`Proposals (0 total)`沒有記錄的下降原因, 和ITE -5重播 同樣的死AG_COVERAGE_H002因為DOAdadup沒有抓住發電機 接收到的,當時的門投的建議。

**實施計劃:**五個兄弟計劃 依依附序列降落

|序列|計劃|優先權|獨立性|
|---|---|---|---|
| 1 | [`2026-05-04-evidence-bundle-attempt-aware-plan.md`](./2026-05-04-evidence-bundle-attempt-aware-plan.md) (P6) |死後技能正確性|獨立|
| 2 | [`2026-05-04-regression-debt-accounting-completeness-plan.md`](./2026-05-04-regression-debt-accounting-completeness-plan.md) (P1) |易變性|獨立|
| 3 | [`2026-05-04-patch-identity-normalization-plan.md`](./2026-05-04-patch-identity-normalization-plan.md) (P2) |第2週期的結構先決條件|重新執行前需要的|
| 4 | [`2026-05-04-typed-proposal-failure-outcomes-plan.md`](./2026-05-04-typed-proposal-failure-outcomes-plan.md) (P4) |型別`NO_STRUCTURAL_CANDIDATE`供應商|需求前P3 |
| 5 | [`2026-05-04-question-shape-structural-synthesis-plan.md`](./2026-05-04-question-shape-structural-synthesis-plan.md) (P3) |因果關係|取決於P1 + P2 + P4 |

**公司紀律說明:**第3輪從一個執行基線開始(現在7點`2423b960`)。關閉時的命題-delta門需要7Now空間+至少一個額外空間(航空公司`2afb0be2`再執行是自然的第二)。直到兩個空間重新執行,同時開啟第3週期旗,該週期將保留PLANNED內FLIGHT (無SHIPPED從一次執行中可能提出的索賠).

#### 第1節:公司執行

| `opt_run_id` | Genie Space |域名|基線%|最終百分比|目標QID(編號) |終止時難倒QID|死後路徑|
|---|---|---|---|---|---|---|---|
| `2423b960-16e8-41d4-a0cb-74c563378e05` | `01f128aea2c210559cffb663d9c58282` | `7now_delivery_analytics_space` | 89.47% | 89.47% | `gs_026` (第1號) | `gs_026` (`H001 plural_top_n_collapse`), `gs_021` (`H002 missing_filter`) | [`runid_analysis/2423b960-16e8-41d4-a0cb-74c563378e05/postmortem.md`](./runid_analysis/2423b960-16e8-41d4-a0cb-74c563378e05/postmortem.md) |

#### 第2節:屍體集中

|叢集標識|圖案|執行(編號)它出現在|階段/`decision_type` |失敗的桶|技術,它浮出水面|
|---|---|---|---|---|---|
| `C-3-A` |交叉摺疊補丁- ID 碰撞: 在同一母提案下有兩個不同的補丁, 但槓桿不同(`L1` add_column_synonym + `L5` update_instruction_section)兩張郵票`expanded_patch_id = "P001#2"`. CAP RECONCILIATION顯示`P001#1, P001#2, P001#2`– 對不相關的補丁使用相同的字串。迴圈 2 任務 3'sDOA選中的建議書簽名會使其崩潰, 使解禁不具有注入性 。| `2423b960` (第1號) | `applier` / `_stamp_expanded_patch_identity` | `INSTRUMENTATION_GAP` |需要的原始鏈巖CAP RECONCILIATION; `gso-postmortem`沒有標記它|
| `C-3-B` |退縮債務會計在`pre_row`缺少或`row_status`不贊成`hard_failure_qids`標記`soft_to_hard_regressed_qids`和`passing_to_hard_regressed_qids`但是沒有`unknown_to_hard`剩下的,所以沒有無常 抓住孤兒。`gs_001`在Ister-1標記中,軟-硬過渡被低估。| `2423b960` (第1號) | `acceptance_decision` / `decide_control_plane_acceptance` | `OBSERVABILITY_GAP` |需要交叉檢查問題計數與標記;`gso-postmortem`沒有標記它|
| `C-3-C` |Lever-5 結構閘門正確放下僅限指令的建議SQL- 形成根源(`missing_filter`, `plural_top_n_collapse`),但沒有合成回落火。`ordered_list_by_metric`原型存在於[`archetypes.py:220`](../src/genie_space_optimizer/optimization/archetypes.py)和`run_cluster_driven_synthesis_for_single_cluster`存在於[`cluster_driven_synthesis.py:658`](../src/genie_space_optimizer/optimization/cluster_driven_synthesis.py);電線缺口是,電機在結構門下降時,沒有強制要求合成。| `2423b960` (標註 2+5), `2afb0be2` (斜體 2`gs_009`) | `proposal_generation_structural_gate` / `lever5_structural_gate_records` | `GATE_OR_CAP_GAP` | `gso-postmortem` (C-3-D作為相關可觀察性差距) |
| `C-3-D` |三條截然不同的"無候選狀態"路徑崩潰成同一顯示:((單位:千美元))發電機退回0份提案(滑鼠3/4`2423b960`), (3個P-4)僅放下指令(提子數2/5`2423b960`), ((c) 聯合國)合成嘗試但無型號匹配。(3個P-4)釋出結構化決定記錄(`RCA_UNGROUNDED`常規). 死後必須進行逆向工程((單位:千美元))數字(3個P-4)由greping為大門的傳言日誌線。| `2423b960` (2 -5號), `2afb0be2` (標註符 3-5) | `proposal_generation` | `OBSERVABILITY_GAP` | `gso-postmortem` (技能問責門失敗) |
| `C-3-E` |死後的證據 將錨捆在**第一個**匹配`lever_loop`任務`job_run.tasks`- 當任務失敗時(這4次試跑),而捆綁則默默地錯過了可分析的成功記錄。`611621809299494`. | `2423b960` (4次失敗+1次成功嘗試) | `tools/evidence_bundle.py` | `INSTRUMENTATION_GAP` |需要的手冊`databricks jobs export-run`; `gso-postmortem`沒有標記它|

#### 第3節:特設小組假設

```text
P6 (AG-3-E): Evidence-bundle attempt-aware lever_loop selection
  Cluster: C-3-E
  RCA: tools/evidence_bundle.py:331 picks the first task whose
       task_key=='lever_loop'; ignores result_state.
  Causal target: tools/evidence_bundle.py — _select_lever_loop_task
       helper that ranks by (state==SUCCESS desc, end_time desc) and
       records all failed attempts under
       evidence/failed_lever_loop_attempts/<task_run_id>.json.
  Expected effect: future runs with multiple lever_loop attempts
       anchor to the latest SUCCESS automatically; failed attempts
       are still available as per-attempt JSONs for error-class
       scanning.
  Negative-space: when only one attempt exists, behavior is
       identical to today.
  Feature flag: none (observability-only, strictly better)
  Plan ref: 2026-05-04-evidence-bundle-attempt-aware-plan.md.

P1 (AG-3-B): Regression-debt partition completeness
  Cluster: C-3-B
  RCA: decide_control_plane_acceptance partitions
       out_of_target_regressed into soft_to_hard / passing_to_hard
       only; missing pre_row or predicate disagreement silently
       drops the qid out of attribution.
  Causal target: control_plane.py — add
       unknown_to_hard_regressed_qids field +
       assert_regression_debt_partition_complete invariant,
       wired into harness after each acceptance call.
  Expected effect: every new-hard out-of-target qid lands in
       exactly one of three buckets; orphan attribution fails
       loud at runtime, not silently in markers.
  Negative-space: partition is provably disjoint; replay
       byte-stability holds.
  Feature flag: GSO_REGRESSION_DEBT_INVARIANT (default on).
  Plan ref: 2026-05-04-regression-debt-accounting-completeness-plan.md.

P2 (AG-3-A): Lever-qualified expanded patch ids
  Cluster: C-3-A
  RCA: _stamp_expanded_patch_identity at applier.py:2233 builds
       child_id = f"{parent_id}#{child_index}" without lever
       qualification. Two parents under the same proposal_id but
       different levers produce identical expanded ids.
  Causal target: applier.py:_stamp_expanded_patch_identity (id
       format) + patch_selection.py:_proposal_id +
       static_judge_replay.py:_proposal_id (preference order).
  Expected effect: cross-lever collisions disambiguate to
       L1:P001#2 vs L5:P001#2; Cycle 2 Task 3 DOA dedup becomes
       injective.
  Negative-space: when flag off, legacy unqualified format is
       preserved; replay byte-stability holds.
  Feature flag: GSO_LEVER_QUALIFIED_PATCH_IDS (default on).
  Plan ref: 2026-05-04-patch-identity-normalization-plan.md.

P4 (AG-3-D): Typed proposal-failure outcomes
  Cluster: C-3-D
  RCA: three "no candidate state" failure modes collapse into one
       display; lever5_structural_gate_records uses generic
       RCA_UNGROUNDED reason.
  Causal target: rca_decision_trace.ReasonCode (3 new values),
       decision_emitters.py (proposal_generation_empty_record +
       no_structural_candidate_record + lever-5 reason update),
       run_output_contract.py (3 stdout markers),
       tools/marker_parser.py (3 parsers).
  Expected effect: postmortems can distinguish proposer-empty
       from gate-dropped-instruction-only from no-structural-
       candidate without raw-stdout grepping.
  Negative-space: observability-only; no behavior change. Lever-5
       reason code becomes more specific.
  Feature flag: none (observability-only).
  Plan ref: 2026-05-04-typed-proposal-failure-outcomes-plan.md.

P3 (AG-3-C): Forced structural synthesis on lever-5 drop
  Cluster: C-3-C
  RCA: harness reads lever-5 gate drops but does not invoke
       run_cluster_driven_synthesis_for_single_cluster as a
       guaranteed fallback. When synthesis returns None (budget,
       safety cap, archetype miss), the path silently moves on.
  Causal target: cluster_driven_synthesis.py
       (ClusterSynthesisResult dataclass with attempted_archetypes
       provenance) + harness.py
       (_should_force_structural_synthesis predicate +
       _consume_structural_synthesis_buffer for next-iter pickup).
  Expected effect: SQL-shape RCAs (plural_top_n_collapse,
       missing_filter, etc.) get an add_example_sql proposal
       generated by the existing ordered_list_by_metric
       archetype; if synthesis legitimately can't, a
       NO_STRUCTURAL_CANDIDATE record fires (P4 supplies the
       reason).
  Negative-space: when flag off, lever-5 gate drops without
       synthesis fallback (legacy behavior).
  Feature flag: GSO_FORCE_STRUCTURAL_SYNTHESIS_ON_LEVER5_DROP
       (default on).
  Plan ref: 2026-05-04-question-shape-structural-synthesis-plan.md.
```

#### 第4節:特色旗幟

|旗幟|預設|禁用|計劃|
|---|---|---|---|
| `GSO_REGRESSION_DEBT_INVARIANT` |開啟| `=0` | P1 |
| `GSO_LEVER_QUALIFIED_PATCH_IDS` |開啟| `=0` | P2 |
| `GSO_FORCE_STRUCTURAL_SYNTHESIS_ON_LEVER5_DROP` |開啟| `=0` | P3 |
| (P4 + P6只有可觀察性) | — | — | P4, P6 |

#### 第5節:大門結果

|門|結果|證據|
|---|---|---|
|位元組穩定重播(取消旗幟) | TBD每個任務|每個計劃的任務N步驟“重播套件執行”——每次執行後必須持有13個透過/2個跳過|
|全單位+整合掃描| TBD每個任務|每個計劃的任務N步驟"執行更大的套房"——只有先前存在的失敗(`test_no_applied_recovery::test_harness_marks_no_applied_bundle_as_dead_on_arrival`, `test_applier_audit::test_harness_prints_applier_decisions_on_skip_eval`)可能會持續|
|技能問責制| P6 (證據組合)縮小C-3-E差距;P4 (型別結果)關閉 C-3-C 和 C-3-D 的空白。SHIP在此之前P3和迴圈2體再執行, 否則對再執行的屍檢分析 具有相同的可觀察性孔。| n/a |
|公司三角洲(懸掛旗幟) | TBD7 Now + airlines 等待執行|假設:現在7點`2423b960`3次迭代中應匯合一次P3發射頂Nexample_sql(單位:千美元)`gs_026`備註amissing_filter example_sql(單位:千美元)`gs_021`2. 航空公司`2afb0be2`{\fn黑體\fs22\bord1\shad0\3aHBE\4aH00\fscx67\fscy66\2cHFFFFFF\3cH808080}應該有一次相似的匯合P3覆蓋`gs_009`頂級倒塌。|

#### 第6節:決定

**週期 3 狀態 :PLANNED.**拯救了五個兄弟計劃;沒有執行。P6 → P1 → P2 → P4 → P3這尊重每個相依:

- P6首先,因為每個後續的主體 重新執行的分析 取決於捆綁錨 正確的嘗試。
- P1 + P2是獨立的可觀察性+結構修補; 要麼是下一個。P2是一個更嚴格的限制, 因為迴圈 2 程式重新執行**MUST NOT**執行前P2 (聯合國DOA在此之前,分類賬是非注射的).
- P4是打入理由碼的供應商P3發射,沒有P4, P3因為`NO_STRUCTURAL_CANDIDATE`記錄回落到一個通用的理由 死後除了槓桿 -5門的下降,無法分辨出來。
- P3是產生因果關係的實際變化SQL- 選手,最後一塊土地;P3 SHIPS.

#### 第7節:下一個週期的種子

```text
C-3-A-followup (seed): cycle 2 DOA dedup correctness audit
  Run(s) observed: 2423b960-16e8-41d4-a0cb-74c563378e05
  Hypothesis for next cycle: once P2 lands, the Cycle 2 corpus re-run
       on the airline space MUST verify _doa_selected_proposal_signatures
       contains lever-qualified ids. If still not, the DOA dedup is
       still broken and Cycle 2 Task 3 needs a new behavioral test.
  Blocking on: P2 SHIPPED + Cycle 2 corpus re-run on airline.

C-3-B-followup (seed): retire C-2-A and C-2-B as legacy seeds
  Run(s) observed: cross-cycle bookkeeping
  Hypothesis for next cycle: C-2-A (postmortem rollback-class
       miscategorization) and C-2-B (F3 strategist coverage gaps with
       missing RCA cards) should be re-evaluated post-Cycle-3
       corpus re-run. C-2-A may move into a dedicated gso-postmortem
       skill plan; C-2-B may close as covered by Cycle 1's existing
       bucket_driven_ag_selection work.
  Blocking on: Cycle 3 corpus re-run.

C-3-C (seed): notebook entrypoint run_id_widget regression
  Run(s) observed: 2423b960 (2 of 5 lever_loop attempts failed on
       RuntimeError: get_run_context: run_id_widget is required)
  Hypothesis for next cycle: Databricks job repair re-creates the
       widget context inconsistently. Fix is in the lever-loop
       notebook entrypoint (cite the file in the next plan), not in
       the optimizer logic.
  Blocking on: a small dedicated plan ("preserve run_id widget on
       Databricks job repair"); not a Cycle 3 task.

C-3-D (seed): Phase H assembly degradation persists
  Run(s) observed: 2423b960 + 2afb0be2 (both runs report
       phase_h_assembly_skipped_or_failed and
       phase_b decision_records_total=0 even though the export-only
       fixture has all iteration records).
  Hypothesis for next cycle: already covered by
       2026-05-05-run-output-contract-stdout-flush-plan.md;
       not a new cycle, just unblock the existing plan.
  Blocking on: stdout-flush plan implementation.
```

### 第7期——2026-05-04——Lever-6覆蓋SQL- 形成根源

**靈感:** [`docs/runid_analysis/2afb0be2-88b6-4832-99aa-c7e78fbc90f7/postmortem.md`](./runid_analysis/2afb0be2-88b6-4832-99aa-c7e78fbc90f7/postmortem.md)同一航空公司的兩次嘗試,即Cycle-2後:

- 嘗試`993610879088298` (重試): 在兩個迭代中匯合到100%. Iter-1AG1搭載Lever -6`add_sql_snippet_filter`; 斜線-2AG2還排放了L6。`gs_009 missing_filter`由L6候選人解決。
- 嘗試`596465849524605` (新的濃縮後執行): 以95.8%的強度耗盡了5次重複。`add_sql_snippet_*`補丁。`gs_009 missing_filter`終止合同時仍然很困難。

兩跑都撞到了同一個星團(`H001 gs_009 missing_filter`, `recommended_levers=[3,5,6]`, `root_cause=missing_filter`)同樣的RCA。差異源為LLM策略家的非定型補丁型別選擇. 第7迴圈透過確定在上游火災時強制一名Lever-6候選人來關閉差異.

#### 第1節:公司執行

| `opt_run_id` | Genie Space |域名|基線%|最終百分比|目標QID(編號) |終止時難倒QID|死後路徑|
|---|---|---|---|---|---|---|---|
| `2afb0be2-88b6-4832-99aa-c7e78fbc90f7` (`596465849524605`) |航空公司| airline_ticketing_and_fare_analysis | 87.5% | 95.8% | gs_009 | gs_009 | [`postmortem.md`](./runid_analysis/2afb0be2-88b6-4832-99aa-c7e78fbc90f7/postmortem.md) |
| `2afb0be2-88b6-4832-99aa-c7e78fbc90f7` (`993610879088298`) |航空公司| airline_ticketing_and_fare_analysis | 87.5% | 100.0% | gs_009 | (無) | (相同; 重試嘗試) |

#### 第2節:屍檢分組——重複的調查結果

|叢集標識|圖案|執行(編號)它出現在|階段/`decision_type` |失敗的桶|技術,它浮出水面|
|---|---|---|---|---|---|
|C-7-A級|戰略家非決定性省略 Lever-6(`add_sql_snippet_*`)(單位:千美元)SQL- 形成根源(`missing_filter`, `wrong_aggregation`等 類.)即使是組`recommended_levers`包含`6`L6是推薦的修正;在否則可以解決的硬QID上產生執行中的差異.| `596465849524605` (差異來源); `993610879088298` (差異修正示例) | `Proposal Generation` / `proposal_generated` | `LEVER_COVERAGE_GAP` (新桶; 尚未連線`failure_bucketing.py`如果模式重現,可推遲到第8迴圈。) | `gso-lever-loop-run-analysis`交叉嘗試 diff|

#### 第3節:AG假設(對)

```text
AG-7-A: Force one Lever-6 candidate when SQL-shape AG has no add_sql_snippet_* patch
  Cluster: C-7-A
  RCA: When the strategist's AG slate for a hard SQL-shape cluster contains zero add_sql_snippet_* patches, the loop never explores the lever that closed `gs_009` on the retry. Forcing one L6 attempt (gated on root_cause ∈ _SQL_SHAPE_ROOT_CAUSES, recommended_levers ∋ 6, hard target_qids non-empty, no L6 already present) eliminates the variance.
  Causal target: src/.../optimization/harness.py — predicate (`_should_force_lever6_proposal`), force-emit helper (`_force_lever6_proposal_for_ag`), and one guarded call at the per-AG post-aggregation site immediately following the P3 forced-structural-synthesis block.
  Expected effect: airline `596465849524605` retry on flag-on lands an `add_sql_snippet_filter` for `gs_009` and converges to 100% (matching `993610879088298`).
  Negative-space: flags-off airline replay byte-stable at `BURNDOWN_BUDGET=0`; per-question-shape clusters (`recommended_levers=(3,5)` from Cycle 2 Task 4) MUST NOT be touched.
  Feature flag: GSO_REQUIRE_LEVER6_FOR_SQL_SHAPE_RCA
  Plan ref: 2026-05-04-cycle-7-lever-6-coverage-sql-shape-plan.md (T1, T2, T3)
```

#### 第4節:本週期採用的特色旗幟

|旗幟|預設|觸控|孤立試驗|
|---|---|---|---|
| `GSO_REQUIRE_LEVER6_FOR_SQL_SHAPE_RCA` |關| `harness._should_force_lever6_proposal`; `harness._force_lever6_proposal_for_ag`; 利用每個AG的彙總後插入網站| `tests/unit/test_cycle_7_force_lever6_predicate.py::test_predicate_false_when_flag_off`, `..._true_when_all_conditions_met` |

#### 第5節:大門結果

|門|狀態|證據|
|---|---|---|
|位元組穩定重播(取消旗幟) | PASS每一T1-T3型| `pytest packages/genie-space-optimizer/tests/replay/test_lever_loop_replay.py::test_run_replay_airline_real_v1_within_burndown_budget -xvs`時間`BURNDOWN_BUDGET=0` (13個綠色有效閘門) |
|公司三角洲(開啟旗幟) | PENDING新型航空公司試跑Cycle-6認證後|航空公司`596465849524605`濃縮後重試`GSO_REQUIRE_LEVER6_FOR_SQL_SHAPE_RCA=1`; 期望終端100%使用`gs_009`解決`add_sql_snippet_filter` |
|技能問責制——`gso-lever-loop-run-analysis`表面`GSO_LEVER6_FORCED_V1` | LANDED在 T2 時| `parse_lever6_forced_marker`暴露;死後模板新增a`Lever-6 forced (Cycle 7)`與現有的`Iteration budget (Cycle 5 T1)`線條|

#### 第6節:決定

`HOLD`——除第6輪驗證外,程式碼著陸。`SHIPPED`之後:
1. 第六輪驗證結束於新的真實...Genie飛機執行。
2. 7環形三角洲大門透過新航空公司`GSO_REQUIRE_LEVER6_FOR_SQL_SHAPE_RCA=1`.
3. `_flag_default_on`移民承諾(單行更改為`require_lever6_for_sql_shape_rca_enabled`).

#### 第7節:下一個週期的種子

```text
C-7-B (seed): Strategist's AG-emit prompt does not enumerate `recommended_levers` from the cluster.
  Run(s) observed: `596465849524605`
  Hypothesis for next cycle: feeding `recommended_levers` into the strategist prompt as a hard constraint reduces the variance source upstream of the post-hoc force-emit fix.
  Blocking on: Cycle 7 corpus measurement; if N3 fully closes the variance, this seed is downgraded to "nice to have."

C-7-C (seed): Clusterer / RCA root-cause flips for the same QID across iterations (N4 from `596465849524605` postmortem).
  Run(s) observed: `596465849524605` (gs_009 root_cause flips `plural_top_n_collapse` -> `missing_filter` between iterations).
  Hypothesis for next cycle: per-QID root-cause memory persists RCA findings across re-clustering unless explicitly contradicted.
  Blocking on: ≥2 corpus runs reproducing the flip pattern.
```

---

### 週期8(2026-05-05)- 一貫的警告和降級政策

**觸發執行 :** `2026-05-05 06:56:03 UTC`啟動槓桿啟動`airline_ticketing_and_fare_analysis`. ``gs_009``被逃難前仲裁人隔離(``_執行_仲裁員_更正``);在環繞過程中,一個不同叢集中的副作用補丁將其移動到過路集中;``assert_quarantine_attribution_sound``提出什麼實際上是理想的結束狀態("一個隔離的qid恢復")並打破了迴圈。

**計劃:** [`2026-05-05-invariant-warn-and-degrade-policy-plan.md`](./2026-05-05-invariant-warn-and-degrade-policy-plan.md).

**目標:**沒有``盜版錯誤``從``src/genie_space_optimizer/``CI / 重播選擇透過``GSO_INVARIANT_STRICT=1`` (或現有的``GSO_DECISION_EMITTER_STRICT=1``); 生產部署預設值**寬大**因此,一個單一的漂移事件不會使操作員花費一次多點輸入執行.

**建築**

|站點|幫助|易降解|
|---|---|---|
| ``assert_quarantine_attribution_sound`` (``control_plane.py:1007``) |繩子``_執行_檢疫_歸屬_變化`` |釋放從``correction_state["quarantined_qids"]``+ 發射``QID_RELEASED_FROM_QUARANTINE``記錄 +``GSO_INVARIANT_VIOLATION_V1``標記|
| ``assert_regression_debt_partition_complete`` (``control_plane.py:662``) |繩子``_執行_迴歸_債務_分割槽_變化`` |只記賬: 發售``REGRESSION_DEBT_PARTITION_INCOMPLETE``記錄 + 標記; 接受結果不變|
| ``_主張_上限_養護`` (``patch_selection.py:145``) |新設``on_violation``寬度+``reconcile_cap_conservation``純助手|切換額外/ 墊缺失``裁決=“已放棄”理由=”cap_conservation_repaired"``; 傳送打入的記錄 + 標記|
| ``_建置_內容提要_線條`` (``evaluation.py``, ``GSO_ASSERT_ROW_CANONICAL=1``分支) |新設``on_violation``kwarg 透過策略路由|日誌警告+ 以空理由繼續;``GSO_ASSERT_ROW_CANONICAL=1`` AND ``GSO_INVARIANT_STRICT=1``還在籌錢|
| ``assert_soft_cluster_currency`` (``control_plane.py:1054``) |已覆蓋上游``cluster_formation_recovery.recover_from_soft_cluster_drift``;不需要新套件| (已儲存的回收款) |

**提交**

- ``(單位:千美元)``- N4 T1型:``invariant_policy.py``模組+6單元測試。
- ``f89eab3 (中文(簡體) ).``- N4 T2+T3:5個新的``理由程式碼``值,4個鍵入的發射器幫助器,``gso_invariant_violation_marker``+8單元測試.
- ``ca7d4fa (法語)``− N4 T4:``_執行_檢疫_歸屬_變化``+ 帶線``harness.py:13699``+4單元測試.
- ``2221eea (韓語)``- N4 T5型:``_執行_迴歸_債務_分割槽_變化``+ 帶線``harness.py:11195``+3單元測試.
- ````− N4 T6+T7:``reconcile_cap_conservation`` + ``on_violation``開啟``_主張_上限_養護``+6單元測試.
- ``6aba438號``- N4 T8型:``on_violation``開啟``_建置_內容提要_線條``+3單元測試.

**核查**

- 55次透過完整的N4單元測試套房(``test_invariant_policy``, ``test_quarantine_lenient_release``, ``test_regression_debt_partition_lenient``, ``test_cap_conservation_repair``, ``test_summary_judges_lenient``, ``test_decision_emitters``, ``test_run_analysis_contract``).
- 13透過 / 2 跳過``test_lever_loop_replay``時間``BURNDOWN_BUDGET=0``每次犯規後; 重放位元組穩定值, 因為``run_replay``步行預錄事件,從不援引新的幫助者。

**生產違約合同**

``GSO_INVARIANT_STRICT``這是**預設關閉**/重播工具設定(或``GSO_DECISION_EMITTER_STRICT``後退時)來保持佈線錯誤的響度故障模式。``GSO_INVARIANT_VIOLATION_V1``死後捆綁中的標記——標記頻率本身就是一種健康訊號.

**狀態 :** SHIPPED.


## 第10期——RCA定位迴圈控制可靠性( L)(2026-05-05)

**鎖定執行 :** [`1099b152-8655-4f1e-ab43-1240a9400280`](./runid_analysis/1099b152-8655-4f1e-ab43-1240a9400280/postmortem.md)

**工作流程(全部預設值):**

- W1 - (英語).`rca_ungrounded_record`被竊聽不合適...RCA分組(`GSO_RCA_UNGROUNDED_RECORDS_ENABLED`); 套件`unresolved_rca_records`過濾到 AG 發射的叢集 。
- W2 — 非洲集團`Levers ⊇ cluster.recommended_levers` (`GSO_AG_LEVERS_UNION_RECOMMENDED`); `union_ag_levers_with_recommended`幫助, 連線到`diagnostic_action_group_for_cluster` (AG 分解器也使用)外加時`build_ag_emit_prompt_clusters_block`為戰略家的提示。
- W3 — 迴圈 7 N3 力- Lever-6 無聲路徑的輸入結果(`GSO_LEVER6_FORCE_TYPED_OUTCOMES`); 替換`harness.py:16135-16146`吞進去`LEVER6_FORCE_LLM_DECLINED` / `LEVER6_FORCE_RAISED` / `PROPOSAL_GENERATION_EMPTY`透過`_emit_force_l6_outcome`.
- W4 — 補丁意識窄 L6 替換(`GSO_L6_NARROW_REPLACEMENT_PATCH_AWARE`); `narrow_replacement_diagnosis`分割槽過濾器對measure/expression傳送`NARROW_NOT_APPLICABLE`時間HCRF有L5的站點example_sql倒車
- W5 — (英語).DOA指紋補丁體匹配(`GSO_DOA_FINGERPRINT_PATCH_BODY_MATCH`); `DoaFingerprintBuffer`兩項指數`patch_retry_signature`和`patch_body_fingerprint`,捕捉`update_instruction_section ↔ rewrite_instruction`形狀分裂。
- W6 — 高原守備計數趨同- Quarantined hard qids(`GSO_PLATEAU_COUNTS_QUARANTINED`); `compute_current_hard_qids`設定代數幫助器將隔離的qids折回"仍然堅硬"的設定,所以迴圈9W2開放硬質的崗哨火.
- W7——單源建議書消費旗.(`GSO_PROPOSAL_TRACE_ONE_SOURCE`); `compute_proposal_consumed_flag`純幫助者登陸未來trace/acceptance-emit移民人數(無內線`consumed=...`電話站點HEAD今天,所以遷移是沒有的).
- W8 — (英語).`AG_LEVERS_UNIONED`鍵入W2的可觀察性;`emit_ag_levers_unioned_if_widened`在 AG-emit 定稿站點安裝了電線, 讀取`_levers_before_union`從工會幫助者。

**核查**

- 3613透過 / 1 跳過 / 3 x 整個失敗GSO單元測試套件(``測試tests/unit/- q (英語).``).
- 13透過 / 2 跳過``test_lever_loop_replay``時間``BURNDOWN_BUDGET=0``對於旗下和旗上兩種配置——重播位元組穩定性在兩個方向上保持.

**生產違約合同:**所有八輪10旗艦預設CI/replay每個工具集`GSO_*=0`儲存位元組穩定遺留路徑(PF-3 基線 13透過/ 2 跳過).

**公司三角洲:**航空空間上執行的體積Databricks調動後的工作空間和在後屍檢中記錄的情況`runid_analysis/<post-cycle-10-run-id>/`.

**狀態 :** SHIPPED.


## Phase H重複內容完整性(2026-05-05)

**鎖定執行 :** [`1099b152-8655-4f1e-ab43-1240a9400280`](./runid_analysis/1099b152-8655-4f1e-ab43-1240a9400280/postmortem.md)

**計劃:** [`2026-05-05-phase-h-iteration-content-completeness-plan.md`](./2026-05-05-phase-h-iteration-content-completeness-plan.md)

**已修復的缺陷 :**

- D1 — 操作員筆錄中缺少重複。 執行 1099b152 的筆錄為 567 位元組(僅頁首)因為兩個回滾迭代在內容迴轉時退出`continue`在最終內容-人口塊執行之前。 Tasks T1-T7.
- D2 — 階段01 / 03 / 06 / 07 未捕獲至MLflow4個`_StageCtx`硬碼初始化`mlflow_anchor_run_id=None`這樣`wrap_with_io_capture`短路。任務 T8。
- D3——09階段(接受情況)記錄了投入,但沒有產出/決定。`wrap_with_io_capture`當被包裹的階段升起時跳過輸出/ 決定。 任務 T9 。

**迭代結果(`exit_path`)**

`_build_iteration_summary_dict`現在暴露出一個犬類迭代-結果標籤`exit_path`。數值:

- `completed`- 迭代是乾淨的
- `rolled_back`——內容後退回滾.(執行 1099b152 路徑).
- `applier_failed`- 至少用一個補丁加起來
- `post_grounding_skip` — RCA著陸門掉了所有補丁
- `proposals_empty`——戰略家退回AG零提案.
- `ag_identity_skip`——AG與禁藥套件相撞.
- `no_pending_ags_first_pass`——AG在抵達時死亡;倖存者空虛.
- `no_pending_ags_second_pass`—— AG 前快照失敗; 倖存者空 。
- `skipped_no_applied_patches`所有補丁都落在了輻射門上
- `no_actionable_clusters`——不再保留硬/軟叢集.
- `strategy_zero_ags`——戰略家返回零AG.
- `in_progress`- 印章前結巴(設定`_stamp_iteration_stub`緊接著`iteration_counter += 1`); 只有當未來的程式碼路徑跳過兩者時才可見`_finalize_iteration_summary`和身體的終結。

製造器顯示為`- exit_path: <value>`在重複的彙總塊。


## 第11期——誠實迴圈試驗(2026-05-05)

**Anchor 執行 :** [`1099b152-8655-4f1e-ab43-1240a9400280`](./runid_analysis/1099b152-8655-4f1e-ab43-1240a9400280/postmortem.md) (航空公司), [`3b050ec5-4032-457f-a785-2d1a3942a097`](./runid_analysis/3b050ec5-4032-457f-a785-2d1a3942a097/postmortem.md) (7NOW (英語).)

**工作流程 :**

- T1 - T8 電話(任務 1 - 8): 鍵入`producer_exception_record`(a) 在19個生產點上,整個水管;`manifest.missing_pieces`而不是被默默吞沒Phase H顯示驗證已宣告路徑 。
- T9 - 電話T12 (任務 9 - 12): 8 套間(I1 - I8 (中文(簡體) ).)覆蓋Phase B記錄完整性、槓桿一致性、接受桶分割槽、靜音-重試守護、重播有效性、顯示路徑等同性,RCA修正存在和高原輸入正確性 套件用每個週期的二進位制決定門連線到迭代上
- T13 (任務13):戰略家AG-emit槓桿聯盟(`GSO_AG_LEVERS_UNION_RECOMMENDED`)——關閉I2未來執行.
- T14 (任務14): 診斷小組`missing_filter`• L6(`GSO_DIAGNOSTIC_AG_MISSING_FILTER_L6`)——關閉root-因為濾波器形狀的硬叢集.
- T15 (任務15): 回滾後從行程分類賬中輸入高原(`GSO_PLATEAU_JOURNEY_LEDGER_SOURCE`)——關閉I8未來執行.
- T16 (任務16): 偽造探測器 doc骨架落地.
- T17 (任務 17, 本條目): 投影濃縮`_fixture_to_evidence`+試執行.

**試點執行——二進位制結果:**

豐富`_fixture_to_evidence`預測產生的迭代級別`ags`, `applied_patches`, `acceptance_decision`, `open_hard_cluster_ids`, `rca_cards_present`, `selected_ag_id`, `proposal_count`,以及`applied_patch_body_fingerprints`從修正的`decision_records`和`strategist_response`這使8種變化無常的套房在記錄的死後模式中具有可見度。

|修正線|違反|不定身份證明|細節|
|---|---|---|---|
|航空公司(`1099b152`) | 1 |一級| `same_body_fingerprints_after_rollback``AG_DECOMPOSED_H004`重新應用相同的補丁體`['P001#1', 'P001#2', 'P001#3']`倒轉1~2|
|7NOW (英語).(`3b050ec5`) | 3 |一級| `consecutive_empty_proposals_same_ag``AG1`連續重複對0份提案(2→3, 3→4, 4→5) |

**結果:案件B——兩個修正裝置發生I4火災。**

一級(`no_silent_retry`)是捕獲兩種失敗模式的不變數: 倒轉後同一體重新應用(航空公司)和零提案的旋轉位置(7NOW (英語).)兩者在交叉執行的屍檢中被記錄為主要迴圈控制故障,其中不變數I1,I2,I3,I5,I6,I7,I8在兩種修正裝置上都是綠色的.

**第12週期範圍(由本結果命名):**I4——執行aDOA (不重試)守護符可以檢測同體-指印重施和連續的空心-建議旋轉,或者對建議進行潛水,或者終止叢集。守護符必須在AG選擇前開火,而不是在回滾檢測後開火。

**核查**

- 4歲`tests/replay/test_invariants_against_fixtures.py` (2載+2試驗診斷).
- 3712透過 / 8 跳過 / 3 x 全部失敗`tests/unit tests/replay`套間在`BURNDOWN_BUDGET=0`.

**狀態 :** SHIPPED (案例B——兩種修正名稱上的不常變的ID I4).

**狀態 :** SHIPPED.
