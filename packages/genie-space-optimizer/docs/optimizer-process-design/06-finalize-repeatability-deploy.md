# 06——完成,可重複,部署.

## 目的

槓桿迴圈產生一個*候選人*超過列車基準的配置 。 任務 5(最後敲定)第6條(部署)確定該候選人是否足以運送,如果是的話,將它安全地運送到鋪設或跨工作空間的目標。

> **心理框架**
> 完成是最佳化器的*通用化測試*部署是其*升級門*。它們共同確保船舶的配置是被證明的配置,而不是上次編輯的配置。

## 推廣管道

```mermaid
flowchart LR
    CAND[Candidate config<br/>from lever loop]
    HOPE[Held-out evaluation]
    REPS[Repeatability passes]
    REVIEW[MLflow review session]
    CHAMP[Champion LoggedModel]
    APPROVE{Approval<br/>granted?}
    DEPLOY[Cross-env deploy]
    TARGET[Target Genie Space]

    CAND --> HOPE
    HOPE --> REPS
    REPS --> REVIEW
    REVIEW --> CHAMP
    CHAMP --> APPROVE
    APPROVE -->|yes| DEPLOY
    APPROVE -->|no| HOLD[Hold for follow-up]
    DEPLOY --> TARGET

    classDef prove fill:#0f172a,stroke:#06b6d4,color:#e2e8f0
    classDef gate fill:#1e293b,stroke:#f59e0b,color:#fef3c7
    classDef ship fill:#172554,stroke:#3b82f6,color:#dbeafe
    class CAND,HOPE,REPS,REVIEW prove
    class APPROVE gate
    class CHAMP,DEPLOY,TARGET ship
```

## 5. 定稿

### 5.1 超時評價

在試跑前和*從沒見過*將候選人的配置透過被擱置的問題完成,並使用同樣的評分CODE + LLM法官小組 列車基準使用。

```mermaid
flowchart LR
    BENCH[Versioned benchmark]
    BENCH -->|train split| LL[Lever Loop<br/>uses these]
    BENCH -->|held_out split| FN[Finalize<br/>uses these only here]

    classDef wall fill:#7f1d1d,stroke:#ef4444,color:#fee2e2
    class BENCH wall
```

**為什麼這很重要:**一個擊敗列車的選手*超尺寸*如果被擱置的準確性比火車嚴重差,則候選人被標記為超合身,操作者決定是否發貨。

**產出:** `finalize/held_out_scoreboard.json`與每個問題的判決 和總體擱置 與火車三角洲。

### 5.2 重複通行證

同樣的候選人配置透過列車基準執行**無次數** (預設 3)測試分數是否為*穩定*正在重審中。

```mermaid
sequenceDiagram
    participant H as Harness
    participant E as Evaluator
    participant J as Judges

    loop pass 1..N
        H->>E: run train benchmark
        E->>J: score
        J-->>E: verdicts
        E-->>H: pass-N scoreboard
    end
    H->>H: compute repeatability metrics<br/>(mean, variance, drift)
```

**為什麼這很重要:** LLM- 分級得分可能很吵。 考生的精確度在執行間波動8%, 即便其平均值很高, 也仍然不可信。 重複性會把差異變成一個可見的衡量標準 。

**產出:** `finalize/repeatability_scoreboard.json`重複性計分器透過`make_repeatability_scorers`輸入[`optimization/scorers/__init__.py`](../../src/genie_space_optimizer/optimization/scorers/__init__.py).

### 5.3 MLflow審查會議

產生審查會議以結束URL- 一個MLflowGenAI儀表板聚集在一個地方:

- 基線記分牌.
- 每個被接受的迭代反射條目.
- 被擱置的記分牌。
- 重複性記分牌.
- 完全穿透的痕跡樹.
- 候選人`space_config.json`diff 對原作。

這是人類審查員在部署前的標誌

### 5.4 冠軍晉升

如果操作員選擇晉級,候選人配置將登記為**記錄模式**明確`champion`別名。這使得配置:

- 可發現於Unity Catalog作為註冊模式。
- 版本,因此未來執行可以與之前的冠軍進行比較.
- 可複製——註冊文物正是部署的.

**源錨 :**

- `_run_finalize`輸入[`optimization/harness.py`](../../src/genie_space_optimizer/optimization/harness.py)
- 可重複性傳動 :`run_repeatability_evaluation`輸入[`optimization/evaluation.py`](../../src/genie_space_optimizer/optimization/evaluation.py)

## 6. 部署

### 6.1 deploy_check (僅讀驗證)

`deploy_check`是乾燥的門。它驗證:

- 目標Genie SpaceID 解析度,由最佳化者的身份書寫.
- 目標UC的相依性(目錄、計劃、表格、引數檢視)存在,並匹配冠軍配置的引用。
- 交叉式驗證上下文(工作空間標誌,OBO上下文(如果適用))無效。
- 這個冠軍 = 目標配對有批准記錄.

`deploy_check`寫入目標。它唯一的輸出是`deploy_check.json`每個維度都有判決

### 6.2 deploy_execute (唯一的寫步驟)

`deploy_execute`執行實際Genie API PATCH推動冠軍配置到目標空間。

```mermaid
flowchart TB
    SRC[Source workspace<br/>champion LoggedModel]
    BR[deploy bridge:<br/>fetch artifact + auth]
    PATCH[Genie Space PATCH<br/>on target]
    REC[Deployment record<br/>in MLflow]
    TGT[Target Genie Space<br/>updated + tagged]

    SRC --> BR
    BR --> PATCH
    PATCH --> TGT
    PATCH --> REC

    classDef ship fill:#172554,stroke:#3b82f6,color:#dbeafe
    class SRC,BR,PATCH,REC,TGT ship
```

**是什麼讓PATCHED:**

- 表格許可列表(Lever 1變動).
- 計量檢視繫結(Lever 2).
- TVF約束(Lever 3).
- 加入規格(Lever 4).
- 指令塊 -GSL短期計劃(Lever 5).
- SQL示例庫(Lever 6).
- 來自Lever 0.

**是什麼沒有被阻止:**

- 僅限操作的後設資料(標題、所有者、共享設定)被儲存在目標。
- 在最佳化器已知的補丁表面之外的任何部分都未受影響.

**產出:**

- 目標Genie Space更新。
- `deploy_execute.json`在成功狀態下,before/afterdiff,和部署時間戳。
- 一個MLflow連線源執行的部署記錄, 冠軍模式URI,並瞄準空間標識。

**源錨 :**

- `deploy_check`和`deploy_execute`輸入[`optimization/harness.py`](../../src/genie_space_optimizer/optimization/harness.py)
- 十字路口:[`jobs/run_cross_env_deploy.py`](../../src/genie_space_optimizer/jobs/run_cross_env_deploy.py)

### 6.3 同工作空間與交叉工作空間

部署支援兩個目標:

- **相同的工作空間,不同的Genie Space.**當最佳化器執行在prod空間的"Stage"副本上時使用,顧客希望將它推廣到cononic prod空間.
- **不同的工作空間。**當最佳化發生在 adev/staging工作空間和prod生活於別處。交叉env路徑解決兩個工作空間中的認證,並將註冊的模型文物作為行動態載體。

在兩種模式中,承運人是**登記MLflow模型**從來沒有原始檔案副本,這保證了部署的東西是最後敲定的。

```mermaid
flowchart LR
    subgraph SRC [Source workspace]
        RUN[GSO run]
        CHAMP[(Champion<br/>LoggedModel)]
        RUN --> CHAMP
    end

    subgraph TGT [Target workspace]
        TARGET[(Target Genie Space)]
    end

    CHAMP -->|patch_space_config| TARGET
```

## 核准和可審計性

批准不是承諾資訊,而是記錄下來的。部署任務在批准之前進行核查。`deploy_execute`任何部署的審計線索包括:

|專案|證明|
|------|-----------|
|列車基準版本|UC 表格版本|
|淘汰基準版本|UC 表格版本|
|基線分數| MLflow執行文物|
|入球記分牌| MLflow執行文物|
|延期+可重複分數| MLflow執行文物|
|冠軍模式URI | MLflow註冊模式|
|核准記錄|以部署捆綁記錄|
|目標空間pre/post維夫| `deploy_execute.json` |

任何人都可以問 "為什麼這樣做Genie Space並獲得一個完整的答案。

## 失敗回收

|失敗|什麼保持乾淨|恢復|
|---------|-----------------|----------|
|比火車還糟的被擱置(超尺寸) |原始碼空格和上一個冠軍|運算子選擇延伸槓桿迴圈或接受部分收益|
|可重複性差異太大|原始碼空格和上一個冠軍|以更高的可重複性重新執行完成`N`;考慮收緊LLM法官提示|
| `deploy_check`失敗|目標不變|解決目標相依性(UC 參考、認證、批准)並重新執行檢查|
| `deploy_execute`部分失敗|目標可能處於混合狀態——API每個補丁操作失敗快速|重新執行`deploy_execute`; 已應用補丁的同位素|
|交叉驗證錯誤|目標不變|重新整理符號並重執行|

## 操作員的欺騙表

```
Held-out:      proves it generalizes
Repeatability: proves it's stable
Review:        proves a human signed off
Champion:      one immutable artifact
deploy_check:  validates target without writing
deploy_execute: PATCHes the proven config to the target
```

## 常見誤讀(避免)

- **"最終化只是另一個評價".**這是*常規化*評測,有意針對從未使用過最佳化器的問題.
- **"冠軍是最新的配置".**不,冠軍是*晉升*即是最後敲定的候選人 最新QQ冠軍
- **"Cross-env部署是危險的,因為工作空間不同".**橫跨env路徑使用註冊模型作為載體和`deploy_check`寫入前驗證目標阻隔。 危險表面被限制 。

## 下一步

- 讀取[07 — MLflow觀察和法官](07-mlflow-observability-and-judges.md)用於儲存審計線索的 文物和追蹤堆疊
- 讀取[01 — 最佳化精神模型](01-optimizer-mental-model.md)在向利益攸關方展示部署故事之前,框架與利益攸關方一起使用。
