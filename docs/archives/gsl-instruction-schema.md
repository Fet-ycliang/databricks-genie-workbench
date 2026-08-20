# GSL 指示 Schema

## 為何需要 schema

兩個 Agent 會寫入 `text_instructions`：

- **Create Agent** — 使用者建立新 Genie Agent 時產生初始區塊。
  new space.
- **Optimizer (GSO)** — rewrites the block as part of
歷來兩者使用不同的撰寫慣例，因此含有 `## Terminology` 標題的 Create Agent 輸出，可能被預期使用 `PURPOSE:` 全大寫標題的最佳化器移除。本文件是 Create Agent 採用的共用詞彙，讓輸出從頭到尾一致。最佳化器會在 Workbench 0.1（#91、#173）遷移至此 schema。

## 區段詞彙
Agent space with `## Terminology` headers could be stripped by an
五個標準區段。請依此順序呈現；**省略空白區段**——不要留下空標題。
shared vocabulary the Create Agent targets so the output is
| # | 標題 | 內容 |
Workbench 0.1 (#91, #173).

## 區段詞彙

| 4 | `## CONSTRAINTS` | 硬性護欄：絕不可顯示的內容（PII 欄位、秘密）、不可執行的操作（cross-join、忽略必要 filter）。 |
| 5 | `## Instructions you must follow when providing summaries` | 摘要自訂行為：四捨五入規則、必要注意事項與日期範圍陳述。此標題是 Databricks 核准的原文字串——不要改寫。 |

| # | 標題 | 內容 |
|---|---|---|
| 1 | `## PURPOSE` | One or two bullets stating the space's scope and audience. |
- **全大寫（`## PURPOSE`）或標題／句首大小寫（`## Purpose`）皆可接受。** Prompt 與未來的驗證器會將兩者視為相同。由於 Databricks 文件明確指定該字串，摘要行為區段維持句首大小寫。
- 每項規則使用**短橫線項目**（`- …`）。每個項目只保留一個想法。
- 區段之間保留**空白行**。
- **項目中不可放 SQL。** SQL 應放在 `sql_snippets`（可重複使用的運算式與 measure）或 `example_question_sqls`（完整查詢模式）中。這是掃描器規則——請參閱 `backend/services/scanner.py` 的 `_SQL_IN_TEXT_RE`。

## 格式規則

## 原文範例
- **ALL-CAPS (`## PURPOSE`) or title/sentence case (`## Purpose`) is acceptable.**
  Prompts and future validators treat them interchangeably. The summary-behavior
  section stays in sentence case because Databricks docs call that exact string out.
- **Dash bullets** (`- …`) for each rule. Keep one idea per bullet.
- **區段之間保留空白行.**
- **項目中不可放 SQL.** SQL goes in `sql_snippets` (reusable
  expressions and measures) or `example_question_sqls` (full query
  patterns). The detector is structure-aware (scanner v2) — natural-
  language prose like "Do not join X to Y" or "Where applicable" is
  NOT flagged; only SQL with clause structure (`SELECT … FROM`,
  `WHERE ident op`, `JOIN ident ON`, `GROUP BY col`, etc.) triggers
  the check. Source: `looks_like_sql_in_prose` / `sql_in_text_findings`
  in
  [`packages/genie-space-optimizer/src/genie_space_optimizer/iq_scan/scoring.py`](../packages/genie-space-optimizer/src/genie_space_optimizer/iq_scan/scoring.py).
- **總內容維持 ≤ 2,000 characters** — the IQ Scanner's soft
  threshold in check #4 (text-instructions length). Longer blocks push
  out higher-value SQL context in the Genie prompt window.
- **每個項目都應參照具體資產** (table, column,
  user phrase) or be a specific behavioral rule. Vague guidance ("be
  helpful", "follow best practices") is an anti-pattern per Databricks.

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

Per <https://docs.databricks.com/aws/en/genie/best-practices>,
`text_instructions` 是最後手段。 The following content belongs in
GSO 目前會輸出**較寬的全大寫純文字區段詞彙**（請參閱 `packages/genie-space-optimizer/src/genie_space_optimizer/common/config.py` 的 `INSTRUCTION_SECTION_ORDER`／`INSTRUCTION_FORMAT_RULES`）。

| 內容 | 目標設定層 |
|---|---|
## 參考
| Full example queries and multi-step query patterns | `instructions.example_question_sqls` |
- Databricks 最佳作法：https://docs.databricks.com/aws/en/genie/best-practices
| Table / column documentation | table `description` / `column_configs[].description` / `synonyms` |

- 完整統一 epic：#173（Workbench 0.1）
- IQ Scanner 支援此 schema 的檢查：`backend/services/scanner.py` 檢查 #4（文字指示長度 + SQL-in-text）

## Agent 專屬行為

### Create Agent

Emits the section vocabulary above when generating a new space. Each
section is one or more bullets. 輸出形狀維持
`content: list[str]` during this near-term pass; migration to the
canonical single-item `[full_text]` shape is tracked in #177
(Workbench 0.1).

### Optimizer（GSO）——尚未遷移

GSO currently emits a **wider section vocabulary in ALL-CAPS plain
text** (see
`packages/genie-space-optimizer/src/genie_space_optimizer/common/config.py`
`INSTRUCTION_SECTION_ORDER` / `INSTRUCTION_FORMAT_RULES`).

完整 GSO 對齊 (Markdown format, narrower vocabulary, content
routing to `sql_snippets` / `join_specs` / `example_question_sqls`,
shared Python module) is tracked in epic #173.

## 參考

- Databricks best practices: <https://docs.databricks.com/aws/en/genie/best-practices>
- Genie Space serialized schema: <https://docs.databricks.com/aws/en/genie/conversation-api#understanding-the-serialized_space-field>
- Near-term epic: #87 (this doc + #89 Create Agent)
- Full unification epic: #173 (Workbench 0.1)
- IQ Scanner check this schema supports: `backend/services/scanner.py` check #4 (text-instructions length + SQL-in-text)
