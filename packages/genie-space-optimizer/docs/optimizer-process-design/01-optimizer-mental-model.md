# 01 — 最佳化精神模型

## 目的

本檔案解釋*最佳化者的想法*。任何程式碼之前,任何DAG任何槓桿 — 最佳化器是一種心態:**(單位:千美元)Genie Space是一個正在測試的系統,改進是一個可衡量的結果,而不是一種感覺**.

理解這種心理模式是使用GSO好了,除錯它,呈現它,或擴充套件它。

> **五個字的故事**
> 量度 診斷 干涉 證明 學習

## 問題 最佳化者解決方案

Genie Space看起來像一個聊天表面, 但下面是一個複雜的路徑,SQL- 整合系統,覆蓋Unity Catalog。它可以在演示中給人留下深刻印象,在製作中卻悄悄錯誤。經典的失敗模式是:

1. 主題專家調侃說明.
2. 他們檢查了幾個問題,看"是的,看起來更好",然後把它運走.
3. 兩週後,一個不同的問題悄悄地中斷了,因為一個與加入提示的相互作用,或者一個列同義詞沒有人記得新增.

這是心理模型GSO替換。

```mermaid
flowchart LR
    subgraph OldWay [What is — Tune by intuition]
        A1[Edit instruction] --> A2[Try a few questions]
        A2 --> A3{Looks better?}
        A3 -->|yes| A4[Ship]
        A3 -->|no| A1
        A4 --> A5[Silent regression<br/>discovered later]
    end
```

```mermaid
flowchart LR
    subgraph NewWay [What could be — Optimize by evidence]
        B1[Benchmark questions] --> B2[Baseline score]
        B2 --> B3[RCA-grounded patch]
        B3 --> B4[Judged re-evaluation]
        B4 --> B5{Gain ≥ floor?}
        B5 -->|yes| B6[Accept + snapshot]
        B5 -->|no| B7[Rollback + record reason]
    end
```

上面的對比是核心before/after總數GSO談話。

## 五種心理動作

最佳科學家的迴圈圖 清晰地記錄了優秀科學家的工作方式

```mermaid
flowchart TB
    subgraph Loop [The scientific loop]
        direction LR
        M[Measure<br/>baseline + benchmarks]
        D[Diagnose<br/>RCA evidence]
        I[Intervene<br/>scoped patch]
        P[Prove<br/>post-patch evaluation]
        L[Learn<br/>reflection + next action]
        M --> D --> I --> P --> L --> M
    end
```

### 1. 措施——任何改變前的分數

最佳化者拒絕在沒有起始線的情況下要求改進。 基線評估是不可談判的: 它得分*不變* Genie Space基準和記分的郵票MLflow. 以後每次重複都要根據這個數字而不是根據意見來判斷。

**在程式碼中:** `_run_baseline`輸入[`optimization/harness.py`](../../src/genie_space_optimizer/optimization/harness.py)和`run_evaluation`輸入[`optimization/evaluation.py`](../../src/genie_space_optimizer/optimization/evaluation.py).

### 2. 診斷——任何補丁之前的失敗理論

當問題失敗時,最佳化者不會立即提出修正。它首先會建置一個**RCA分類賬**結構化賬戶*為什麼*每個失敗的行失敗: 加入錯誤, 缺少列同義詞, 缺少指令 ,TVF引數模糊等等。然後它將相關的失敗歸為叢集和主題。

**為什麼這很重要:**無補丁RCA證據是猜測。RCA發現是假設 一個已知的目標。

**在程式碼中:** `build_rca_ledger`輸入[`optimization/rca.py`](../../src/genie_space_optimizer/optimization/rca.py)和`cluster_failures`輸入[`optimization/optimizer.py`](../../src/genie_space_optimizer/optimization/optimizer.py).

### 3. 干涉——每次重複一次有限度的試驗

每個迭代都產生**一個**行動組:鑑於現有證據和先前的思考,戰略家接下來將嘗試的單一最高影響干預。Genie Space.

**為什麼這很重要:**多個同時發生的變化混淆了實驗——如果精確度移動,你無法分辨哪個變化移動了它。每個迭代都有一個範圍化的干預使因果歸屬完整。

**在程式碼中:** `_call_llm_for_adaptive_strategy`和`generate_proposals_from_strategy`輸入[`optimization/optimizer.py`](../../src/genie_space_optimizer/optimization/optimizer.py).

### 4. 證明——根據同一基準重新評價,判斷

應用補丁後, 最佳化器透過相同的計分板和相同的基準重新進行完整的評價。 新的分數與帶載基準相比較。 如果選手後的準確度不清晰`min_gain_pp`,重複為**拒絕和回滾**,即使預調器訊號得到改進。

**為什麼這很重要:**單項標準——"判斷的最後得分實際有改善"——比一組間接訊號更難遊戲.

**在程式碼中:** `decide_acceptance`輸入[`optimization/acceptance_policy.py`](../../src/genie_space_optimizer/optimization/acceptance_policy.py).

### 5. 學習 -- -- 各種迭代的記憶

無論迭代接受還是回滾,最佳化者都會寫一個**反射條目**: 曾經嘗試過什麼,發生了什麼,為什麼,以及現在哪些根源都出現在了“不重複”的設定中。下一個戰略家的呼喚看到了這個歷史。最最佳化的複合體是跨越迭代而不是從零開始學習。

**在程式碼中:** `_build_reflection_entry`和`_resume_lever_loop`輸入[`optimization/harness.py`](../../src/genie_space_optimizer/optimization/harness.py).

## 六個精神鎖定器

這些錨保持了精神模型的精確性.

|概念|普通語言|為什麼這很重要|
|---------|---------------|----------------|
| **基準** |一套版本問題,預計SQL/結果,適用於Unity Catalog |地面真相合同——沒有它,"改善"是無法衡量的|
| **基線** |任何最佳化更改前的分數|控制組|
| **RCA證據** |關於具體問題為何失敗的結構化清單|用診斷代替猜測|
| **行動小組** |重複將嘗試的單一干預|一次一個實驗|
| **安全門** |檢查補丁在計數前必須透過|爆炸半徑和因果擱淺|
| **接受情況** |"評分至少提高得分了嗎?"|唯一決定退步的標準|

## 樂觀主義者的懷疑主義

一種有用的描述方式GSO對利益攸關方:

> "最佳化者在設計上持懷疑態度,它不會接受自己的變化,除非獨立法官說得分實際上得到了改進,每一個補丁都以假說為起點;只有後補證將其推廣到一個事實".

這就是系統安全執行客戶的原因Genie空間:它有一個很強的前身:*多數*補丁不會起作用的,舉證責任在補丁上.

## 來自可審計性的信任

最佳化者不要求任何人接受它的話,每次執行都會產生:

- 人可讀**操作員筆錄**每一次重複一個街區。
- 機器可讀**裁決追蹤**每個門和接受。
- **死後捆綁**輸入MLflow每階段input/output JSON.
- **記錄模式**簡介Genie Space每一個接受迭代前後的配置。
- **追蹤級反饋**將每個法官的裁決和大門裁決與它所提到的問題聯絡起來。

如果顧客問"你為什麼改變這個?"——答案是檔案,而不是故事.

## 當使用此心理模型時

|情況|用這個精神模型...|
|-----------|----------------------------|
|將最佳化器插入客戶端|設定為"計量改進",而不是"AI自動除錯"|
|審查迴歸|讀取拒絕理由和反射項, 而不是補丁 diff|
|除錯停頓的執行|看著RCA證據和大門決定,而不是LLM只有戰略家|
|設計新槓桿|確認它能產生一個假設, 安全性,並被測量|
|上新工程師|在程式碼路徑前教五種精神動作|

## 常見誤讀(避免)

- **"即時最佳化".**不是的,它變了Genie Space配置 — 表格、 列、 度量檢視、 連線、 指令、SQL表示式——和法官的結果,而不是提示。
- **"這是自動修正的東西。"**它提出,大門,應用,評委,或者保持或回滾. 接受標準是頭條,而不是補丁.
- **"它只是一個Eval的繩子。"**評價是十一階段科學迴圈中的一個階段。RCA動作組 門 和接受 電子控制帶只是溫度計
- **"它將取代SAs。"**它壓縮了作品中可測量的部分. 判斷什麼是"足夠可信生產",意味著保持人類.

## 下一步

1. 讀取[02 — 六大任務DAG](02-six-task-dag.md)以觀察精神模型如何對映到混凝土Databricks約伯.
2. 讀取[04 — Lever Loop and theRCA程序spine](04-lever-loop-rca-process-spine.md)去看穿透帶
3. 讀取[07 — MLflow觀察和法官](07-mlflow-observability-and-judges.md)看證據層。
