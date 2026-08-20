# serialized_space JSON Schema（版本 2）

`generate_config` 與 `update_config` 工具的參考資料。這些工具會處理所有機械式格式化
（ID、排序、SQL 分割）。本文件說明它們產生的**輸出**結構。

## 完整範例

```json
{
  "version": 2,
  "config": {
    "sample_questions": [
      {
        "id": "a1b2c3d4e5f60000000000000000000a",
        "question": ["What were total sales last month?"]
      }
    ]
  },
  "data_sources": {
    "tables": [
      {
        "identifier": "catalog.schema.orders",
        "description": ["Daily sales transactions with line-item details"],
        "column_configs": [
          {
            "column_name": "region",
            "description": ["Sales region code: AMER, EMEA, APJ, LATAM"],
            "synonyms": ["area", "territory", "sales region"],
            "exclude": false,
            "enable_entity_matching": true,
            "enable_format_assistance": true,
            "get_example_values": true,
            "build_value_dictionary": true
          },
          {
            "column_name": "etl_timestamp",
            "exclude": true,
            "enable_entity_matching": false,
            "enable_format_assistance": false
          }
        ]
      }
    ],
    "metric_views": [
      {
        "identifier": "catalog.schema.revenue_metrics",
        "description": ["Pre-aggregated revenue metrics by region and time period"],
        "column_configs": [
          {
            "column_name": "period",
            "description": ["Time period for the metric (monthly, quarterly, yearly)"],
            "enable_format_assistance": true
          }
        ]
      }
    ]
  },
  "instructions": {
    "text_instructions": [
      {
        "id": "b2c3d4e5f6a70000000000000000000b",
        "content": [
          "## PURPOSE\n",
          "- Answer questions about order revenue for FY2024 US retail orders.\n",
          "\n",
          "## DISAMBIGUATION\n",
          "- When asked about 'last month', use the previous calendar month.\n",
          "\n",
          "## Instructions you must follow when providing summaries\n",
          "- Round all monetary values to 2 decimal places.\n"
        ]
      }
    ],
    "example_question_sqls": [
      {
        "id": "c3d4e5f6a7b80000000000000000000c",
        "question": ["Show top 10 customers by revenue"],
        "sql": [
          "SELECT customer_name, SUM(order_amount) as total_revenue\n",
          "FROM catalog.schema.orders o\n",
          "JOIN catalog.schema.customers c ON o.customer_id = c.customer_id\n",
          "GROUP BY customer_name\n",
          "ORDER BY total_revenue DESC\n",
          "LIMIT 10"
        ],
        "usage_guidance": ["Use this pattern for any top-N ranking question by a numeric metric"]
      },
      {
        "id": "d4e5f6a7b8c90000000000000000000d",
        "question": ["Show sales for a specific region"],
        "sql": [
          "SELECT SUM(order_amount) as total_sales\n",
          "FROM catalog.schema.orders\n",
          "WHERE region = :region_name"
        ],
        "parameters": [
          {
            "name": "region_name",
            "type_hint": "STRING",
            "description": ["The region to filter by (e.g., 'North America', 'Europe')"],
            "default_value": {"values": ["North America"]}
          }
        ],
        "usage_guidance": ["Use when user asks about sales filtered by a specific geographic region"]
      }
    ],
    "sql_functions": [
      {
        "id": "e5f6a7b8c9d00000000000000000000e",
        "identifier": "catalog.schema.fiscal_quarter",
        "description": "Calculates the fiscal quarter from a date (fiscal year starts April 1)"
      }
    ],
    "join_specs": [
      {
        "id": "f6a7b8c9d0e10000000000000000000f",
        "left": {"identifier": "catalog.schema.orders", "alias": "orders"},
        "right": {"identifier": "catalog.schema.customers", "alias": "customers"},
        "sql": [
          "`orders`.`customer_id` = `customers`.`customer_id`",
          "--rt=FROM_RELATIONSHIP_TYPE_MANY_TO_ONE--"
        ],
        "comment": ["Join orders to customers on customer_id"],
        "instruction": ["Use this join when relating orders to customer demographics"]
      }
    ],
    "sql_snippets": {
      "filters": [
        {
          "id": "a7b8c9d0e1f20000000000000000000a",
          "display_name": "high value orders",
          "sql": ["orders.order_amount > 1000"],
          "synonyms": ["large orders", "big purchases"],
          "instruction": ["Apply when users ask about high-value or large orders"],
          "comment": ["Threshold aligned with finance team's definition"]
        }
      ],
      "expressions": [
        {
          "id": "b8c9d0e1f2a30000000000000000000b",
          "alias": "order_year",
          "display_name": "Order Year",
          "sql": ["YEAR(orders.order_date)"],
          "synonyms": ["year"],
          "instruction": ["Use for any year-based grouping of orders"],
          "comment": ["Standard date dimension for annual reporting"]
        }
      ],
      "measures": [
        {
          "id": "c9d0e1f2a3b40000000000000000000c",
          "alias": "total_revenue",
          "display_name": "Total Revenue",
          "sql": ["SUM(orders.quantity * orders.unit_price)"],
          "synonyms": ["revenue", "sales", "total sales"],
          "instruction": ["Use for any revenue aggregation"],
          "comment": ["Revenue includes all non-cancelled order line items"]
        }
      ]
    }
  },
  "benchmarks": {
    "questions": [
      {
        "id": "d0e1f2a3b4c50000000000000000000d",
        "question": ["What is average order value?"],
        "answer": [{"format": "SQL", "content": ["SELECT AVG(order_amount) as avg_order_value\n", "FROM catalog.schema.orders"]}]
      }
    ]
  }
}
```

## 驗證規則

### ID
- 所有 ID：恰好為 **32 個小寫十六進位字元**（不含連字號的 UUID）
- 使用 `secrets.token_hex(16)` 產生
- **問題 ID**：`config.sample_questions` 與 `benchmarks.questions` 中的所有 ID，在兩個集合之間都必須唯一
- **指示 ID**：`text_instructions`、`example_question_sqls`、`sql_functions`、`join_specs` 及所有 `sql_snippets` 類型中的 ID 都必須唯一
- **資料行設定**：`(table_identifier, column_name)` 的組合在空間內必須唯一

### 排序（API 會拒絕未排序的陣列）
| 集合 | 排序鍵 |
|---|---|
| `data_sources.tables` | `identifier` 按字母順序 |
| `data_sources.tables[].column_configs` | `column_name` 按字母順序 |
| `data_sources.metric_views` | `identifier` 按字母順序 |
| `data_sources.metric_views[].column_configs` | `column_name` 按字母順序 |
| `config.sample_questions` | `id` 按字母順序 |
| `instructions.text_instructions` | `id` 按字母順序 |
| `instructions.example_question_sqls` | `id` 按字母順序 |
| `instructions.example_question_sqls[].parameters` | `name` 按字母順序 |
| `instructions.sql_functions` | `(id, identifier)` 元組 |
| `instructions.join_specs` | `id` 按字母順序 |
| `instructions.sql_snippets.filters` | `id` 按字母順序 |
| `instructions.sql_snippets.expressions` | `id` 按字母順序 |
| `instructions.sql_snippets.measures` | `id` 按字母順序 |
| `benchmarks.questions` | `id` 按字母順序 |

### SQL 格式
- `sql` 欄位：字串陣列，每個子句各自位於一個元素，並以 `\n` 結尾
- `sql_snippets` 需要資料表限定的資料行參照：`table_alias.column_name`
- 篩選器絕不得包含 `WHERE` 關鍵字——只能包含布林條件
- `join_specs.sql`：恰好 **兩個元素**——(1) 以反引號括住的條件 `` `alias`.`col` = `alias`.`col` ``；(2) `--rt=FROM_RELATIONSHIP_TYPE_...--` 關聯註解。**沒有 `--rt=` 註解時，API 會以 protobuf 剖析錯誤拒絕要求**。
- `join_specs` 必要欄位：`id`、`left`（物件：`identifier` + `alias`）、`right`（物件：`identifier` + `alias`）、`sql`（2 個元素）。選用欄位：`comment`、`instruction`。**省略 `left` 或 `right` 會造成 protobuf 剖析錯誤。**

### 大小限制
- `version`：必要。必須為 `2`。
- `text_instructions`：每個空間最多 **1** 個項目。每個 content 元素**必須以 `\n` 結尾**（API 會在沒有分隔符的情況下串接；省略 `\n` 會使文字連在一起）。關於區段詞彙與格式規則（PURPOSE / DISAMBIGUATION / DATA QUALITY NOTES / CONSTRAINTS / summary-behavior），請參閱 `docs/archives/gsl-instruction-schema.md`。
- 總指示最多 **100** 個（每個範例 SQL、每個函式，以及文字區塊各 1 個）。
- 資料表識別碼：三層命名空間 `catalog.schema.table`。
- 個別字串：最多 25,000 個字元。
- 陣列項目：每個陣列最多 10,000 個。
- 基準測試答案：每個問題恰好 1 個答案，格式必須為 `"SQL"`。

### 提示比對（column_configs）
- `enable_format_assistance`：顯示代表性值，協助 Genie 了解資料格式
- `enable_entity_matching`：將使用者用語與實際資料行值比對（例如「NY」→「New York」）
- `get_example_values`：擷取資料行的範例值作為內容
- `build_value_dictionary`：建立不同值的字典，以進行精確比對
- `enable_format_assistance` 與 `enable_entity_matching` 在 API 中預設為 **OFF**，但 `generate_config` 預設會對未排除的資料行將其設為 **ON**
- `enable_entity_matching` 要求 `enable_format_assistance` 也必須為 true
- 當 `exclude: true` 時，全部設為 `false`

## 工具使用指南

### 初始建立：`generate_config`
LLM 提供內容；工具負責格式化（ID、排序、SQL 分割）。
```
generate_config(
  tables=[{"identifier": "cat.sch.tbl", "description": "...", "column_configs": [...]}],
  sample_questions=["What is total revenue?", "Show top customers"],
  text_instructions=["Revenue = SUM(amount).", "Fiscal year starts April 1."],
  example_sqls=[{"question": "Top 10 customers", "sql": "SELECT ..."}],
  measures=[{"alias": "total_rev", "sql": "SUM(amount)", "display_name": "Total Revenue"}],
)
```

### 建立後變更：`update_config`
直接修補現有設定——不需重新建置、不產生新 ID，立即完成。
```
update_config(actions=[
  {"action": "enable_prompt_matching"},
  {"action": "update_instructions", "instructions": ["New instruction line 1"]},
  {"action": "add_example_sql", "question": "...", "sql": "SELECT ..."},
])
```
接著呼叫 `update_space(space_id=...)` 推送變更。
