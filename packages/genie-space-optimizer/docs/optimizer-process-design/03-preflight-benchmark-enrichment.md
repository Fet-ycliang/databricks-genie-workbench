# 03 — 試跑前、基準、濃縮

## 目的

任務1、2和3DAG轉生Genie Space本檔案解釋了這種轉變是如何發生的,以及為什麼在槓桿迴圈能夠做任何可信的事情之前需要每個步驟。

> **心理框架**
> 試跑前建造實驗室。 基準+基準校準儀器。 濃縮清潔板凳。 只有這樣, 槓桿迴圈才能開始科學。

## 設定管道

```mermaid
flowchart LR
    subgraph PF [1 Preflight]
        PF1[Fetch space config]
        PF2[Resolve UC metadata]
        PF3[Run IQ scan]
        PF4[Generate / refresh<br/>benchmarks]
        PF5[Split train / held_out]
        PF6[Init MLflow experiment]
        PF1 --> PF2 --> PF3 --> PF4 --> PF5 --> PF6
    end

    subgraph BL [2 Baseline]
        BL1[Run train benchmark<br/>through unmodified space]
        BL2[Score with CODE<br/>+ LLM judges]
        BL3[Log trace feedback]
        BL4[Persist baseline<br/>scoreboard]
        BL1 --> BL2 --> BL3 --> BL4
    end

    subgraph EN [3 Enrichment]
        EN1[Diff space ↔ UC]
        EN2[Generate metadata<br/>patches Lever 0]
        EN3[Apply patches]
        EN4[Re-evaluate]
        EN5[Set effective baseline]
        EN1 --> EN2 --> EN3 --> EN4 --> EN5
    end

    PF --> BL --> EN
```

## 1. 試跑前詳情

### 1.1 獲取空間配置

一個版本快照Genie Space是透過Genie API。快照是最佳化器的*真實源檢視*執行時的空間是什麼樣子的。

- **已抓取的欄位 :**標題、描述、表格允許列表、指令、SQL例項庫、 度量檢視、 TVFs、 加入和GSL指令塊。
- **儲存於 :** `space_config.json`在執行輸出捆綁中,帶有MLflow文物連結.

### 1.2 解決UC後設資料

每個表格的空間參考,最佳化器拉動Unity Catalog後設資料 :catalog/schema成員、 包含型別、 表格註釋、 列註釋和標籤的完整列列表。 這是關於*存在哪些資料*,無論是什麼Genie Space目前已經知道了。

```mermaid
flowchart LR
    SP[Space config:<br/>tables it lists] --> CHECK{Resolve in UC?}
    CHECK -->|yes| MD[Metadata bundle:<br/>columns, types, comments, tags]
    CHECK -->|missing| FAIL[Preflight error:<br/>broken table reference]
```

空格引用UC 已不存在的空格引用表會失敗試跑。 這是有意的: 最佳化者拒絕在破損的底物上進行實驗 。

### 1.3 執行智商掃描

IQ掃描應用了定型規則集(檢視後端`scanner.py`在工作臺應用中 用於Cononic 12 檢查)並生成結構問題列表——缺少描述,未描述的欄目被指令引用,詞彙術語衝突等等。掃描輸出為RCA燃料:它給Lever 0和槓桿-跳動戰略家 在已知問題上開始。

### 1.4 生成/更新基準

基準是:*合同*這定義了“好”對這個空間的意義。Unity Catalog,並至少包含一個問題,即預期SQL/結果,和adifficulty/category標記 。

基準建置者 :

- 如果空間還沒有基準, 使用空間域提示和表格集生成新問題 。
- 重新整理問題後設資料(例如,預期成果)如果計劃變了
- 對問題進行驗證。

### 1.5 拆分列車/held_out

這種分割是最佳化器中最重要的線條之一.

```mermaid
flowchart LR
    BENCH[Versioned benchmark]
    BENCH --> TRAIN[train split<br/>used during lever loop]
    BENCH --> HELD[held_out split<br/>not seen until finalize]

    classDef wall fill:#1e293b,stroke:#ef4444,color:#fee2e2
    class BENCH wall
```

之間的牆**火車**和**held_out**作為洩漏門執行 : 槓桿環的評審員不允許看到被擱置的問題; 最終階段是被擱置的評分的唯一消費者。 如果一個補丁只因為記住了列車組而起作用, 最終完成將會趕上它。

### 1.6 初始化MLflow

試跑前登記冊aMLflow執行時的實驗,用空格 ID 標記父執行,修改,槓桿設定,並獲得下限,建立基於角色的孩子執行(操作員 - 顯示執行, 評分執行, 法官執行)其餘的管道都寫著

## 2. 基線評價細節

### 2.1 得分數

列車基準中的每行都要求未修改Genie Space。模型發出aSQL詢問和結果。

- **CODE法官:**確定性檢查。SQL執行 。 結果是否與預期的策略相符 ?SQL使用預期的表格?
- **LLM法官:**模式級檢查。答案是否符合預期的商業意義?SQL選擇正確的引數檢視 ? 響應是否正確處理nulls/edge案子嗎?

兩個班級組成如下:[`optimization/scorers/__init__.py`](../../src/genie_space_optimizer/optimization/scorers/__init__.py)透過`make_all_scorers`.

### 2.2 追蹤反饋

每個法官的判決 都歸根結底 透過判斷`mlflow.log_feedback`。結果就是,審查者可以開啟任何失敗的問題,並一目瞭然地看到究竟哪個法官說了什麼和為什麼。

```mermaid
flowchart LR
    Q[Question] --> RUN[Genie Space run]
    RUN --> TRACE[Trace + SQL + result]
    TRACE --> CJ[CODE judges]
    TRACE --> LJ[LLM judges]
    CJ --> FB1[Feedback on trace]
    LJ --> FB2[Feedback on trace]
    FB1 --> SCORE[Scoreboard row]
    FB2 --> SCORE
```

### 2.3 基線記分牌

輸出是一個結構化的記分牌: 每問題pass/fail每名法官、仲裁員後的總體判決、緩期執行以及SQL指紋。這個記分牌是**起始線**以後的每一次迭代都被比對了

> **運算子提示**
> 如果基線分數出乎意料地低,問題幾乎總是基準質量或計分器配置,而不是Genie Space調整前的三角基準。

## 3. 濃縮細節(Lever 0)

### 3.1 濃縮為何是其自身的任務

多數Genie失敗不是因為LLM: 是關於*空間對資料的資訊太少*。稱為`dlvr_st_cd`沒有說明很難使用; 帶有“ 交付狀態程式碼” 註釋的同一列(美國雙字母郵政縮寫)" 很容易。濃縮收穫了UC中存在的後設資料,但還沒有在空間中內含。

### 3.2 濃縮的變化

```mermaid
flowchart TB
    subgraph EN_in [Inputs]
        UC[UC metadata bundle]
        SC[Space config snapshot]
        IQ[IQ scan findings]
    end
    subgraph EN_out [Outputs - safe patches only]
        DESC[Table & column descriptions]
        GLOS[Glossary terms surfaced]
        TAGS[UC tags propagated]
    end
    UC --> Lever0
    SC --> Lever0
    IQ --> Lever0
    Lever0[Lever 0<br/>proactive enrichment] --> DESC
    Lever0 --> GLOS
    Lever0 --> TAGS
```

濃縮補丁是故意的**非行為**:它們新增有助於LLM,但不會改變表格允許列表, 加入語義, 度量定義,或SQL例子。這就是濃縮執行的原因。*外部*槓桿迴圈和*在此之前*安全門:建築安全。

### 3.3 有效基線

濃縮補丁應用後,最佳化器重新執行列車基準. 新得分是:**有效基線**這意味著槓桿迴圈從來沒有獲得過真正只是後設資料衛生的改進的信用 —— 這些收益歸功於濃縮,它們屬於何處。

## 設定後結束狀態

當槓桿迴圈開始時,最佳化器已經生產:

|藝術|住在這裡|用於|
|---------|----------|---------|
| `space_config.json` (濃縮後) |執行輸出捆綁+MLflow文物|迴圈, 完成|
|UC 後設資料捆綁|執行輸出捆綁| RCA階段(槓桿迴圈) |
| `train`基準 +`held_out`基準|統一控制表|迴圈(火車),最後確定(held_out) |
|基線+濃縮後記分牌|執行輸出捆綁+MLflow |槓桿迴圈中的接受比較|
| MLflow實驗 + 執行腳手架| MLflow跟蹤伺服器|所有後來的評價和反饋都寫著|
|IQ 掃描結果|執行輸出捆綁| RCA階段|

```mermaid
flowchart LR
    SETUP[(End of enrichment)]
    SETUP --> CFG[Space config<br/>post-enrichment]
    SETUP --> SCORE[Effective<br/>baseline scoreboard]
    SETUP --> BENCH_T[Train benchmark]
    SETUP --> BENCH_H[Held-out benchmark]
    SETUP --> META[UC metadata + IQ findings]
    SETUP --> ML[MLflow experiment]
```

這是槓桿迴圈的切入點。 空間現在是可測量、 可重複、 可觀察的實驗系統 。

## 常見誤讀(避免)

- **"濃縮總是安全的。"**沒錯*低風險*但是如果UC的評論是錯誤的, 宣傳它是錯誤的。Lever 0擁有自己的檢討路徑; UC 中的重大錯誤必須在原始碼中修正.
- **"基線是地板。"**編號:*有效基線* (濃縮後)表示接受時使用的底線。濃縮前基線是用於歸屬的,而不是用於測量。
- **"Held -out是未使用的噪音。"**存在被擱置的問題*沒錯*在槓桿迴圈中被使用,這就是最終決定的意義所在。

## 下一步

- 讀取[04 — Lever Loop and theRCA程序spine](04-lever-loop-rca-process-spine.md)看看管道佈置後會怎樣
- 讀取[07 — MLflow觀察和法官](07-mlflow-observability-and-judges.md)聯 合 國evaluation/judging基線使用的堆疊。
