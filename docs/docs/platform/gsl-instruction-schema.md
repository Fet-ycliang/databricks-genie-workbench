---
sidebar_position: 3
description: "text_instructions 內容共用的區段詞彙與格式規則。"
---

# GSL 指示 Schema

## 為何需要 schema

兩個 Agent 會寫入 `text_instructions`：

- **Create Agent** — 使用者建立新 Genie Agent 時產生初始區塊。
- **Optimizer（GSO）** — 作為基準測試驅動最佳化的一部分重寫區塊。

歷來兩者使用不同的撰寫慣例，因此含有 `## Terminology` 標題的 Create Agent 輸出，可能被預期使用 `PURPOSE:` 全大寫標題的最佳化器移除。本文件是 Create Agent 採用的共用詞彙，讓輸出從頭到尾一致。最佳化器會在 Workbench 0.1（#91、#173）遷移至此 schema。

## 區段詞彙

五個標準區段。請依此順序呈現；**省略空白區段**——不要留下空標題。

| # | 標題 | 內容 |
|---|---|---|
| 1 | `## PURPOSE` | 說明 Genie Agent 範圍與目標讀者的一或兩個項目。 |
| 2 | `## DISAMBIGUATION` | 澄清問題觸發條件：「使用者詢問 X 但未指定 Y 時，請要求其澄清 Y。」以及術語解析規則：「除非使用者說『fiscal Q1』，否則『Q1』表示 calendar Q1。」 |
| 3 | `## DATA QUALITY NOTES` | 模型需要知道的資料注意事項：NULL 處理、已知錯誤資料列，以及欄位描述未涵蓋的欄位語意。 |
| 4 | `## CONSTRAINTS` | 硬性護欄：絕不可顯示的內容（PII 欄位、秘密）、不可執行的操作（cross-join、忽略必要 filter）。 |
| 5 | `## Instructions you must follow when providing summaries` | 摘要自訂行為：四捨五入規則、必要注意事項與日期範圍陳述。此標題是 Databricks 核准的原文字串——不要改寫。 |

## 格式規則

- 每個區段使用 **Markdown `## Header`**。
- **全大寫（`## PURPOSE`）或標題／句首大小寫（`## Purpose`）皆可接受。** Prompt 與未來的驗證器會將兩者視為相同。由於 Databricks 文件明確指定該字串，摘要行為區段維持句首大小寫。
- 每項規則使用**短橫線項目**（`- …`）。每個項目只保留一個想法。
- 區段之間保留**空白行**。
- **項目中不可放 SQL。** SQL 應放在 `sql_snippets`（可重複使用的運算式與 measure）或 `example_question_sqls`（完整查詢模式）中。這是掃描器規則——請參閱 `backend/services/scanner.py` 的 `_SQL_IN_TEXT_RE`。
- **總內容維持 ≤ 2,000 個字元**——這是 IQ Scanner 檢查 #4（文字指示長度）的軟性門檻。較長的區塊會在 Genie prompt 視窗中擠出價值較高的 SQL 情境。
- **每個項目都應參照具體資產**（資料表、欄位、使用者用語）或成為明確的行為規則。Databricks 認為模糊指引（「提供協助」、「遵循最佳作法」）是不良模式。

## 原文範例

```markdown
## PURPOSE
- Answer questions about order revenue for FY2024 US retail orders.
- Users are merchandising managers — assume retail/e-commerce fluency.

## DISAMBIGUATION
- When the user asks about "customer performance" without a time range, ask them to clarify the period.
- "Q1" means calendar Q1 unless the user says "fiscal Q1".

## DATA QUALITY NOTES
- orders.order_amount is NULL for cancelled rows — filter with is_cancelled = false.
- Returns appear in dim_returns one day after the sale — allow for T+1 reconciliation when joining.

## CONSTRAINTS
- Never show PII columns (customer_email, customer_phone).
- Do not project raw payment tokens.

## Instructions you must follow when providing summaries
- Round percentages to two decimal places.
- Always state the date range used in the summary.
```

## 哪些內容不放入 `text_instructions`

根據 https://docs.databricks.com/aws/en/genie/best-practices，`text_instructions` 是最後手段。下列內容應放在其他設定層：

| 內容 | 目標設定層 |
|---|---|
| Metric／filter／運算式定義（例如 `revenue = SUM(orders.order_amount)`） | `instructions.sql_snippets`（expressions／measures／filters） |
| 完整範例查詢與多步驟查詢模式 | `instructions.example_question_sqls` |
| Join 條件 | `instructions.join_specs` |
| 資料表／欄位文件 | table `description`／`column_configs[].description`／`synonyms` |

讓 `text_instructions` 專注於 Genie 無法從結構化設定推斷的自然語言指引。

## Agent 專屬行為

### Create Agent

產生新 Genie Agent 時會輸出上述區段詞彙。每個區段包含一或多個項目。在近期階段，輸出形狀維持 `content: list[str]`；遷移至標準單一項目 `[full_text]` 形狀的工作追蹤於 #177（Workbench 0.1）。

### Optimizer（GSO）——尚未遷移

GSO 目前會輸出**較寬的全大寫純文字區段詞彙**（請參閱 `packages/genie-space-optimizer/src/genie_space_optimizer/common/config.py` 的 `INSTRUCTION_SECTION_ORDER`／`INSTRUCTION_FORMAT_RULES`）。

完整 GSO 對齊（Markdown 格式、較窄的詞彙，以及將內容路由至 `sql_snippets`／`join_specs`／`example_question_sqls` 的共用 Python 模組）追蹤於 epic #173。

## 參考

- Databricks 最佳作法：https://docs.databricks.com/aws/en/genie/best-practices
- Genie Space serialized schema：https://docs.databricks.com/aws/en/genie/conversation-api#understanding-the-serialized_space-field
- 近期 epic：#87（本文件 + #89 Create Agent）
- 完整統一 epic：#173（Workbench 0.1）
- IQ Scanner 支援此 schema 的檢查：`backend/services/scanner.py` 檢查 #4（文字指示長度 + SQL-in-text）
