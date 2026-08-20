# 02 — 六大任務DAG

## 目的

此文件是操作者的最佳化器地圖。 它解釋 6Databricks組成一個完全最佳化的工作任務執行,每個任務都做什麼,它們之間有什麼流動,以及真理的來源在哪裡生活.

> **看著**
> 一次最佳化執行就是一次Databricks任務執行 任務執行有6項任務,每項任務都有單獨的責任和明確的交接.

## 管道

```mermaid
flowchart LR
    PF[1 Preflight<br/>Setup the experiment]
    BL[2 Baseline Eval<br/>Score before changes]
    EN[3 Enrichment<br/>Low-risk context]
    LL[4 Lever Loop<br/>Adaptive optimization]
    FN[5 Finalize<br/>Prove + repeatability]
    DP[6 Deploy<br/>Promote to target]

    PF --> BL --> EN --> LL --> FN --> DP

    classDef setup fill:#0f172a,stroke:#06b6d4,color:#e2e8f0
    classDef measure fill:#0f172a,stroke:#f59e0b,color:#e2e8f0
    classDef change fill:#0f172a,stroke:#ef4444,color:#e2e8f0
    classDef prove fill:#064e3b,stroke:#10b981,color:#ecfdf5
    classDef ship fill:#172554,stroke:#3b82f6,color:#dbeafe
    class PF setup
    class BL,FN measure
    class EN,LL change
    class DP ship
```

此DAG定義在[`packages/genie-space-optimizer/databricks.yml`](../../databricks.yml)。每項任務均為Python進入點[`packages/genie-space-optimizer/src/genie_space_optimizer/jobs/`](../../src/genie_space_optimizer/jobs/).

## 任務參考

### 1. 試跑前 -- --*轉一個Genie Space進入實驗系統*

**它會做什麼**

- 獲取當前Genie Space透過Genie API.
- 決定Unity Catalog後設資料(目錄、計劃、表格、列、說明)由空格引用 。
- 進行智商掃描,發現明顯的衛生問題。
- 生成或重新整理基準問題,然後將其拆分為 a**火車**設定(用於槓桿迴圈)備註a**held_out**設定(尚未確定).
- 設立MLflow實驗,用空間ID和修訂標記執行,並登記操作員-顯示執行角色.

**為什麼這很重要**

Genie Space不能最佳化,直到它成為*可計量*試跑前是它可以測量的

**輸入**

- Genie Space身份證
- 工作空間+catalog/schema用於基準資料集和執行狀態
- 任務引數(最大迭代、加地板、槓桿)

**產出**

- `space_config.json` (簡介)
- UC 後設資料捆綁
- 基準資料集行(UC)`split`欄(`train`或`held_out`)
- MLflow實驗 + 執行腳手架

**源錨**

- `_run_preflight`輸入[`optimization/harness.py`](../../src/genie_space_optimizer/optimization/harness.py)
- 階段助手在[`optimization/preflight.py`](../../src/genie_space_optimizer/optimization/preflight.py)

---

### 2. 基線評價 -*建立起點線*

**它會做什麼**

- 透過未修改的列車基準執行Genie Space.
- 透過配置的每行計分**CODE法官**和**LLM法官**.
- 日誌跟蹤級反饋(`mlflow.log_feedback`)所以每個判決都基於它判斷的問題
- 堅持基準記分牌.

**為什麼這很重要**

如果沒有基線,則不可能提出改進索賠,以後每次重複都要與這個數字進行比較。

**輸入**

- 試跑前的列車基準
- 未修改的`space_config.json`

**產出**

- `baseline/scoreboard.json`
- 追蹤每個基線問題的ID,標記在MLflow
- 所需初始訊號RCA重複1中

**源錨**

- `_run_baseline`輸入[`optimization/harness.py`](../../src/genie_space_optimizer/optimization/harness.py)
- `run_evaluation`輸入[`optimization/evaluation.py`](../../src/genie_space_optimizer/optimization/evaluation.py)
- 計分器構成[`optimization/scorers/__init__.py`](../../src/genie_space_optimizer/optimization/scorers/__init__.py)

---

### 3. 濃縮(Lever 0) — *適應性變化前的低風險環境*

**它會做什麼**

- 拉動Unity Catalog原為後設資料*沒有*卻被插入Genie Space (表格註釋、欄評論、說明).
- 產生安全濃縮補丁——table/column描述,術語表術語——不改變行為,只改變上下文.
- 應用它們,然後根據列車基準進行重新評估.
- 將結果視為新的有效基準進入槓桿迴圈。

**為什麼這很重要**

許多人 "Genie不能回答"失敗是真正的"Genie從未被告知。"Lever 0處理這些問題中可發現的後設資料子集*在此之前*聯合國LLM策略家開始提出更具侵入性的變化。 這讓槓桿迴圈專注於真正的模糊而非缺失上下文。

**輸入**

- 基線記分牌
- 來自試跑前的 UC 後設資料包

**產出**

- `enrichment/patches.json`
- 更新`space_config.json` (濃縮後基準)
- 用作槓桿-啟動入口的更新記分牌

**源錨**

- `_run_enrichment`輸入[`optimization/harness.py`](../../src/genie_space_optimizer/optimization/harness.py)
- 提案生成表面(用於Lever 0濃縮補丁)輸入[`optimization/stages/proposals.py`](../../src/genie_space_optimizer/optimization/stages/proposals.py)strategy/proposal模組[`optimization/`](../../src/genie_space_optimizer/optimization/)

---

### 4. 自由迴圈 -*科學核心*

**它會做什麼**

槓桿環繞**11個階段RCA過程脊椎**詳細敘述於[04 — 低溫迴圈](04-lever-loop-rca-process-spine.md)。在高階別,每個迭代:

1. 記錄目前的評價狀況。
2. 建置RCA失敗的證據。
3. 組合失敗為主題。
4. 選擇一個**動作組**——影響最大的干預嘗試.
5. 生成針對槓桿的補丁建議.
6. 透過安全門執行提案。
7. 應用倖存的補丁集.
8. 根據列車基準重新評價.
9. 決定接受或回滾 與收益底。
10. 在最佳化器的記憶中寫入一個反射條目.
11. 驗證耗材合同完好無損.

**為什麼這很重要**

這就是可以衡量的改進之處。在這一階段之前的一切都為實驗做準備;在這一階段之後的一切都證明並推進了實驗。

**輸入**

- 濃縮後`space_config.json`和記分牌
- 火車基準RCA配置、 槓桿設定、 增加下限、 最大迭代

**產出**

- 石刻:RCA分類賬 行動組 提案 閘門決定 應用補丁集 後板記分板 接受裁定 反射輸入
- 每個接受的迭代的日誌模式快照
- 最後的脫落`space_config.json` (聯合國*候選人*配置)

**源錨**

- `_run_lever_loop`輸入[`optimization/harness.py`](../../src/genie_space_optimizer/optimization/harness.py)
- 階段登記冊:`STAGES`傾斜[`optimization/stages/_registry.py`](../../src/genie_space_optimizer/optimization/stages/_registry.py)
- 處理階段操作員命令 :`PROCESS_STAGE_ORDER`輸入[`optimization/run_output_contract.py`](../../src/genie_space_optimizer/optimization/run_output_contract.py)

---

### 5. 最後敲定:*證明它概括和重複*

**它會做什麼**

- 執行**held_out**基準(直到現在)透過候選配置。
- 執行列車基準**無次數** (預設 3)計量*可重複性*——同樣的配置在複試下產生穩定的分數嗎?.
- 生成一個MLflow將痕跡、判斷和拒絕原因聯絡起來。
- 將候選配置提升到**冠軍**作為已註冊的日誌模式。

**為什麼這很重要**

擊敗列車基準的配置仍然可能過於適合它。 暫停評估測試收益是否概括化。 可重複性透過測試收益是否穩定。 只有透過兩者的配置才有資格部署。

**輸入**

- 最終`space_config.json`從槓桿迴圈
- 試跑前淘汰基準
- 可重複性透過引數

**產出**

- `finalize/held_out_scoreboard.json`
- `finalize/repeatability_scoreboard.json`
- `finalize/champion_model_uri` (登記MLflow模型)
- 審查會議URL

**源錨**

- `_run_finalize`輸入[`optimization/harness.py`](../../src/genie_space_optimizer/optimization/harness.py)
- `run_repeatability_evaluation`輸入[`optimization/evaluation.py`](../../src/genie_space_optimizer/optimization/evaluation.py)

---

### 6. 部署 -*促進已驗證配置*

**它會做什麼**

- `deploy_check`: 驗證目標環境並確認批准狀態。 這裡沒有寫入 。
- `deploy_execute`:拉起冠軍LoggedModel 文物,應用到**目標** Genie Space (生活在不同工作空間的人),並標記部署在MLflow.

部署任務是引數化的,這樣可以瞄準一個不同的 prodGenie Space在同一工作空間中,或Genie Space在透過交叉env路徑的單獨工作空間中。

**為什麼這很重要**

部署是從"我們可以證明它更好"到"客戶有它"的橋樑。**冠軍配置**,而不是最新的在建工程編輯。

**輸入**

- 冠軍模式URI從最後確定
- 目標工作空間+空間標識
- 核准狀態

**產出**

- Genie Space PATCH適用於目標
- 部署記錄MLflow
- Cross-env 裁決追蹤(適用時)

**源錨**

- `deploy_check`和`deploy_execute`輸入[`optimization/harness.py`](../../src/genie_space_optimizer/optimization/harness.py)
- 交叉內側路徑[`jobs/run_cross_env_deploy.py`](../../src/genie_space_optimizer/jobs/run_cross_env_deploy.py)

## 任務交接地圖

```mermaid
flowchart TB
    PF[1 Preflight] -->|space_config<br/>UC metadata<br/>train+held_out benchmarks<br/>experiment| BL[2 Baseline]
    BL -->|baseline scoreboard<br/>traces| EN[3 Enrichment]
    EN -->|enriched space_config<br/>updated scoreboard| LL[4 Lever Loop]
    LL -->|candidate space_config<br/>per-iter artifacts<br/>LoggedModel snapshots| FN[5 Finalize]
    FN -->|held_out scoreboard<br/>repeatability scoreboard<br/>champion model URI| DP[6 Deploy]
    DP -->|target Genie Space<br/>updated + tagged| OUT((target<br/>workspace))

    classDef stage fill:#0f172a,stroke:#06b6d4,color:#e2e8f0
    class PF,BL,EN,LL,FN,DP stage
```

## 失敗的行為

|任務|如果失敗|恢復|
|------|------------|----------|
|試跑前|執行停止; 無應用|修補benchmark/UC配置和重執行|
|基線|執行停止; 未應用補丁|修補scorer/judge配置和重執行|
|濃縮|補丁已還原;執行繼續原基線|斜體Lever 0 prompts/configuration |
|迴圈|迭代透過`rollback`; 以後的重複可能繼續|在反射條目中檢查拒絕理由|
|最後敲定|冠軍是*沒有*推動; 槓桿-啟動快照保留|重新執行定稿;或接受部分升級|
|部署|目標不變;部署記錄標記失敗|重新執行`deploy_execute`解決目標方問題後|

> **變化**
> 試跑前下游任何任務的失敗不會腐蝕源頭Genie Space。最佳化器保留了預切圖並使用`rollback` (見[`optimization/applier.py`](../../src/genie_space_optimizer/optimization/applier.py))用於在拒絕迭代時恢復配置。

## 操作員的欺騙表

```
Preflight   → "Make it measurable"
Baseline    → "Know the starting score"
Enrichment  → "Add safe context first"
Lever Loop  → "Run experiments, keep what works"
Finalize    → "Prove it generalizes and repeats"
Deploy      → "Promote the proven configuration"
```

## 下一步

- 需要詳細介紹實驗設定嗎?[03 — 試跑前、基準、濃縮](03-preflight-benchmark-enrichment.md).
- 想知道迴圈的每個迭代嗎?[04 — Lever Loop and theRCA程序spine](04-lever-loop-rca-process-spine.md).
- 想聽部署故事嗎?[06——完成,可重複,部署.](06-finalize-repeatability-deploy.md).
