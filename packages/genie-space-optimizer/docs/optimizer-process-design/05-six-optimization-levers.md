# 05 — 六大最佳化列弗

## 目的

此文件解釋最佳化器可以拉動的六個槓桿來改進一個Genie Space,加上永遠**Lever 0——主動濃縮.**任務3DAG。每個槓桿都不同*型別*安全門必須防守不同的隱患

> **心理框架**
> 槓桿不是"AI詭計"的選單 它們是六面體Genie Space配置,在根據證據進行調整時,可以明顯地改變準確性。

峽谷的槓桿名稱`LEVER_NAMES`輸入[`common/config.py`](../../src/genie_space_optimizer/common/config.py).

## 亮點地圖

```mermaid
flowchart TB
    SPACE((Genie Space<br/>score))
    L0[Lever 0<br/>Proactive Enrichment<br/>always-on]
    L1[Lever 1<br/>Tables & Columns]
    L2[Lever 2<br/>Metric Views]
    L3[Lever 3<br/>Table-Valued Functions]
    L4[Lever 4<br/>Join Specifications]
    L5[Lever 5<br/>Genie Space Instructions]
    L6[Lever 6<br/>SQL Expressions]

    L0 --> SPACE
    L1 --> SPACE
    L2 --> SPACE
    L3 --> SPACE
    L4 --> SPACE
    L5 --> SPACE
    L6 --> SPACE

    classDef preflight fill:#0f172a,stroke:#06b6d4,color:#e2e8f0
    classDef data fill:#0f172a,stroke:#3b82f6,color:#dbeafe
    classDef route fill:#0f172a,stroke:#a855f7,color:#f3e8ff
    classDef teach fill:#0f172a,stroke:#10b981,color:#ecfdf5
    classDef center fill:#1e293b,stroke:#f59e0b,color:#fef3c7
    class L0 preflight
    class L1,L2 data
    class L3,L4 route
    class L5,L6 teach
    class SPACE center
```

槓桿自然會組合成三個家庭:

|家屬|列弗爾|它會做什麼|
|--------|--------|-------------|
| **使資料易懂** |L1 表格和列, L2 度量檢視|澄清*資料的含義* |
| **向右方向提問** |L3 TVFs, L4 組合|做一個*正確的查詢路徑*明顯|
| **教我如何回答問題** |L5指令,L6SQL表示式|提供*可重複使用的答案模式* |

Lever 0坐在這個分類之外,因為它是一個**任務** (濃縮)而不是操縱桿干預

## Lever 0——主動濃縮.(永遠)

**目的:**內建空間尚不知道的UC後設資料,所以LLM在拉桿迴圈開始前 將容易贏的球交給它

**典型補丁 :**

- 新增來自UC表格註釋的表格描述.
- 新增來自UC列註釋的列描述和型別提示.
- 表面 UC 標籤(PII,敏感,貶值)因此空間尊重他們。

**它的地址是:**

- "Genie無法選擇正確的表格",因為沒有任何描述區分兩個相似的表.
- "Genie省略一個相關的欄目",因為欄目沒有人類可讀的評論.
- "Genie使用折損表",因為折損標記沒有浮出水面.

**風險簡介:**最低的濃縮補丁*非行為*——它們加入上下文,不會改變語義.Lever 0擁有自己的最小門設定 : 源 UC 欄位必須存在; 補丁不能與已有指令衝突 。

**它執行的地方:** DAG任務3(濃縮),而不是槓桿迴圈。[02 — 六大任務DAG](02-six-task-dag.md)和[03 — 試跑前、基準、濃縮](03-preflight-benchmark-enrichment.md).

## Lever 1表格和列

**目的:**調整空格所使用的表格允許列表和每列後設資料,加上任何列級的同義詞或別名.

**典型補丁 :**

- 當一個RCA分組顯示問題一致地通向不太合適的表格。
- 將同義詞列表新增到其名稱為技術但商業名詞的列中(`dlvr_st_cd`——"交付狀態程式碼".).
- 將一列標為調值以引導Genie遠離它。

**它的地址是:**

- 錯誤的表路由。
- 儘管有不同名稱下的現有資料,但沒有找到列。
- 較之支援的備選方案,寧可設定欄。

**風險簡介:**中度,加表可以擴大爆炸半徑;別名可以碰撞。有關的門是爆炸半徑。(限制每次重複的新增),迴歸護欄(新的別名不能打破一個公認的主題),和結構驗證(允許列表必須引用真實的 UC 物件).

**RCA它消耗的訊號 :**失敗的行SQL引用一個不相關的表格或其中LLM法官標出了"失蹤專欄"

## Lever 2- 計量檢視

**目的:**定義或完善**度量檢視**——可重複使用,受管理的業務衡量標準,表示為:YAML有措施和層面。

**典型補丁 :**

- 促進經常要求的彙總("西部地區每月活躍顧客")進入一個測量檢視,所以Genie可以始終如一地回答
- 完善現有度量視角的維度,以支援一個新的切片問題.
- 標出一個公尺的視角 做一個問題家庭的空洞答案Genie{\fn黑體\fs22\bord1\shad0\3aHBE\4aH00\fscx67\fscy66\2cHFFFFFF\3cH808080}不會重新創造SQL每次都是這樣

**它的地址是:**

- 同一商業問題的答案不一致,因為SQL呼叫之間的變化。
- 緩慢或昂貴的臨時cSQL其中的衡量觀點是便宜和準確的。
- 在BI儀表板和Genie答案是因為他們沒有共同的尺度。

**風險簡介:**中度。 度量檢視變化是被規範的物件; 結構門必須驗證YAML後退式護欄至關重要,因為許多問題都佔用了衡量的視野。

**為什麼它的力量:**量子檢視是*最高貸款*有穩定定義的提問家庭的槓桿——它們讓一個補丁同時修補幾十個故障行.

## Lever 3- 表算函式

**目的:**登記或完善**電視機**封裝引數SQL模式(例如,a`sales_by_region(start_date, end_date, region)`函式).

**典型補丁 :**

- 新增一個TVF來捕捉由RCA組合。
- 新增或重新命名TVF引數Genie可以把它們與自然語言的空檔填充者匹配.
- 文件TVF在空間裡Genie其路由偏好為正確的問題形狀.

**它的地址是:**

- "Genie重生同樣的複合體SQL每次,有時是不正確的。"
- 當自然語言明確包含槽時,缺少引數繫結.
- 前後不一致的日期-距離或區域-過濾語義跨越答案.

**風險簡介:**中高. TVF是真實的資料庫物件;結構門檢查定義,可應用性門檢查功能在宣佈補丁直播前在倉庫中呼叫.

## Lever 4- 加入規格

**目的:**新增、精煉或正確**加入規格**在空格中的表格之間。

**典型補丁 :**

- 何時新增加入字串RCA顯示Genie推斷出錯誤的結合鍵。
- 在兩個共享多個關鍵的表格中標為首選項(例如,偏好`customer_id`結束`email_hash`).
- 當加盟不對稱時新增方向提示(僅左對多).

**它的地址是:**

- 錯誤的連線關鍵被選中LLM.
- 答案中的笛卡爾爆炸是因為加盟被錯誤地推斷.
- 前後不一地計算問題,因為結合語義漂移.

**風險簡介:**高。 加入變化的結果語義。 蓋茨這裡必須包括強大的迴歸護欄 — — 幫助收入問題的加入變化可以無聲地解答問題。

## Lever 5 — Genie Space說明

**目的:**編輯自然語言指令塊——GSL短期計劃(`instructions.text_instructions[0].content`)此...Genie讀作空間的系統提示。

**典型補丁 :**

- 新增一節解釋域名("一個'curned'客戶的意思是 30天不活動").
- 新增路徑規則("對於收入問題,總是從`metric_view.revenue_v1`").
- 新增護欄("從來沒有加入`users`改為`events`電子郵件; 使用`user_id`").
- 刪除或重寫一個與新引數檢視相矛盾的段落.

**它的地址是:**

- 域名詞被誤解.
- Genie選擇一個非詞性SQL儘管已有更好的路徑。
- 訓導既乏味,又多餘,或自相矛盾.

**風險簡介:**中高。 指令是全球性的, 一個單一的編輯可以影響每個問題。 教學- 安全門檢查與現有段落的矛盾; 結構門驗證與GSL近期計劃; 迴歸護欄檢查接受的主題不會斷裂.

**特別說明:** Lever 5必須尊重GSL記錄的近期計劃`docs/archives/gsl-instruction-schema.md` (在工作臺應用程式中)修正代理和建立代理共享此合同。

## Lever 6 — SQL表示式

**目的:**關閉**SQL示例庫**此Genie用於生成查詢時作為內文字引用。

**典型補丁 :**

- 新增一個工作SQL例如,對於提問家庭來說,RCA叢集繼續失敗 。
- 替換 staleSQL使用新引數檢視的示例,或者TVF.
- 刪除一個始終出現在錯誤路徑失敗中的誤導性例子。

**它的地址是:**

- Genie重新生成SQL當已知的好模式存在時,從頭開始。
- 錯誤的樣式或錯誤的視窗函式模式會被複制到不同的答案中 。
- 與當前方案不同的例子。

**風險簡介:**中等。 例項具有影響力, 因為 LLMS 對內文例項高度敏感。 結構門驗證SQL語法和表格引用; 教學-安全門檢查例項不會與指令相矛盾; 迴歸守護符確認先前接受的主題仍然透過.

## 切換到瑕疵

|如果RCA證據顯示...|試試這個槓桿|為什麼|
|------------------------------|----------------|------|
| "Genie使用錯誤的表格"|L1 表格和列|調整許可列表或別名|
|"同樣的商業標準,不同的SQL每次都這樣|L2 度量檢視|集中定義|
|"同樣的引數化模式,脆弱的SQL" |L3 電視機|封裝圖案|
|"錯誤加入選中的關鍵"|L4 組合|明確正確的關鍵|
|"域名誤解"或"錯誤路線"|L5 指令|教給空間規則|
| "Genie革新SQL當一個好的圖案存在時"|L6級SQL表示式|新增詞條示例|
|"上校沒有描述;Genie看不出來是什麼意思"|L0 濃縮|內建 UC 後設資料|

## 自由選擇如何成為補丁

```mermaid
flowchart LR
    EV[RCA evidence:<br/>cluster of similar failures] --> AG[Action Group:<br/>cluster + lever]
    AG --> PROP[Lever-specific<br/>proposal generator]
    PROP --> PATCH[Patch JSON]
    PATCH --> GATES[Safety gates]
    GATES -->|survives| APPLY[apply_patch_set]
    APPLY --> CFG[Updated space_config.json]
```

每個槓桿的建議流經`generate_proposals_from_strategy` (輸入`optimization/optimizer.py`)和提議階段[`optimization/stages/proposals.py`](../../src/genie_space_optimizer/optimization/stages/proposals.py)。每個提案都帶有補丁操作*和*理由說明(哪個RCA它聲稱修補的行),因此大門可以驗證因果擱淺。

## 風險到目標對映

|愛|高風險故障模式|抓住它的門|
|-------|--------------------------|---------------------|
|L0 濃縮|錯誤的UC 註釋作為真理傳播|原始碼驗證+結構門|
|L1 表格和列|異地碰撞|結構門+迴歸護欄|
|L2 度量檢視|計量定義與先前接受的主題不一致|後退護欄|
|L3 電視機|在目標倉庫中無法呼叫函式|可應用性門|
|L4 組合|笛卡爾爆炸或錯鍵漂移|後退護欄(跨問題影響) |
|L5 指令|自相矛盾或陳舊規則|教學安全門|
|L6級SQL表示式|示例與指令相矛盾|教學-安全門+結構驗證|

門邏輯集中在[`optimization/control_plane.py`](../../src/genie_space_optimizer/optimization/control_plane.py)和舞臺特有大門[`optimization/stages/`](../../src/genie_space_optimizer/optimization/stages/).

## 選擇執行的 Lever 設定

GSO執行可以配置以啟用一組槓桿(聯合國`lever_set`任務上的引數)。通用配置:

- **診斷執行 :**濃縮+L1+L5只——低風險衛生+說明書.
- **標準執行 :**六把槓桿(預設).
- **具有侵略性的引數:**濃縮+L2+L6——注重度量衡檢視和例項庫.
- **僅讀安全檢查 :**只有濃縮,沒有槓桿迴圈迭代。

槓桿裝置記錄在MLflow標記和在操作員記錄中引用,所以執行的意圖是可審計的。

## 常見誤讀(避免)

- **"更多槓桿=更多改進".**不一定。每個啟用的槓桿都會擴充套件策略家的假說空間,從而可以稀釋注意力。根據RCA客戶的空間往往會產生證據。
- **"Lever 5"就是此魔法"**指令很有力,但高射線。(度量檢視)和 L6 資料(SQL例項)作為*累計數*槓桿——它們每個補丁都會解決許多問題,並且比指令編輯安全.
- **"L0是強制性的和完整的".**L0 總是在操作,但它只處理後設資料*已存在*如果UC的評論缺失或錯誤,L0沒有收穫,其他槓桿必須完成這項工作.

## 下一步

- 讀取[04 — Lever Loop and theRCA程序spine](04-lever-loop-rca-process-spine.md)用於選擇的槓桿如何成為應用補丁。
- 讀取[06——完成,可重複,部署.](06-finalize-repeatability-deploy.md)以檢視槓桿驅動的變化是如何被證明和運出。
