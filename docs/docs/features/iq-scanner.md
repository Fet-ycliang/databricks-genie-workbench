---
sidebar_position: 2
description: "以確定性的 12 項檢查進行品質評分，並提供三個成熟度層級。"
---

# IQ Scanner

IQ Scanner 是 Genie Agent 設定的**確定性規則式**品質評估引擎。它評估 12 項二元檢查、指派成熟度層級，並產生可採取行動的結果與建議下一步。

不同於以 LLM 為基礎的分析工具，掃描器不需呼叫 LLM 即可立即執行——它直接檢查 `serialized_space` JSON。

### Unity Catalog 增強

評分前，`scan_space()` 會透過 `WorkspaceClient.tables.get()` 從 Unity Catalog 取得資料表與欄位描述，並將其合併至 Agent 設定。因此，即使中繼資料未內嵌在 Genie Agent 設定中，檢查 2（資料表描述）與 3（欄位描述）仍會反映 UC 中存在的中繼資料。現有的內嵌描述絕不會被覆寫。若無法取得 UC 中繼資料（權限、網路），掃描會以僅設定資料繼續執行。

## 評分模型

### 分數：0–12

12 項檢查各值 1 分。檢查不是通過（1 分）就是失敗（0 分），總分範圍為 0 到 12。

### 成熟度層級

| 層級 | 條件 | 意義 |
|------|----------|---------|
| <span className="badge badge--success">Trusted</span> | 12 項檢查全部通過 | Space 已完整設定，且已證實具備準確度 |
| <span className="badge badge--warning">Ready to Optimize</span> | 檢查 1–10 通過（設定完整） | 設定穩固，可進行基準測試驅動的最佳化 |
| <span className="badge badge--danger">Not Ready</span> | 檢查 1–10 任一項失敗 | 必須先處理設定缺口 |

前 10 項檢查評估設定品質；最後 2 項檢查評估最佳化結果——必須執行 Auto-Optimize 才能通過。

## 12 項檢查

### 設定檢查（1–10）

| # | 檢查 | 通過條件 | 失敗時 |
|---|-------|--------------|------------|
| 1 | **資料來源存在** | 至少設定 1 個資料表或 metric view | 「未設定資料表或 metric view」 |
| 2 | **資料表描述** | ≥80% 的資料表具有描述 | 產生結果與新增描述的下一步 |
| 3 | **欄位描述** | ≥50% 的欄位具有描述 | 產生結果與新增描述的下一步 |
| 4 | **文字指示** | 存在且總長度 >50 個字元 | 產生新增商務情境指示的結果 |
| 5 | **Join 規格** | 至少 1 個 join 規格（多來源 Agent） | 產生新增 join 規格的結果 |
| 6 | **資料來源數量 1–12** | 1 到 12 個資料表與 metric view | 產生減少資料來源或採用多 room 架構的結果 |
| 7 | **8 個以上範例 SQL** | 至少 8 組問題－SQL 配對 | 產生新增更多範例的結果 |
| 8 | **SQL 片段** | 至少 1 個函式、運算式、measure 或 filter | 產生新增 SQL 片段的結果 |
| 9 | **Entity／格式比對** | 至少 1 個欄位具有 entity matching 或格式輔助 | 產生在類別／日期／數值欄位上啟用的結果 |
| 10 | **10 個以上基準問題** | 至少 10 個基準問題 | 產生新增基準的結果 |

### 最佳化檢查（11–12）

| # | 檢查 | 通過條件 | 失敗時 |
|---|-------|--------------|------------|
| 11 | **最佳化工作流程已完成** | 存在終端最佳化執行（`CONVERGED`、`STALLED` 或 `MAX_ITERATIONS`） | 「Space 尚未經過最佳化工作流程」 |
| 12 | **最佳化準確度 ≥ 85%** | 最佳化的最高準確度 ≥ 0.85 | 「最佳化準確度為 X%——目標 ≥ 85%」 |

## 嚴重性層級

每項檢查除了通過／失敗外，還有嚴重性：

| 嚴重性 | 意義 |
|----------|---------|
| `pass` | 檢查順利通過 |
| `warning` | 檢查通過但附有建議（例如資料表描述達 90%——目標為 100%） |
| `fail` | 檢查失敗——會產生結果 |

警告不會降低分數，但會提供改善建議。

## 輸出結構

掃描器會傳回：

```json
{
  "score": 8,
  "total": 12,
  "maturity": "Not Ready",
  "checks": [
    {"label": "Data sources exist", "passed": true, "detail": "5 table(s) configured", "severity": "pass"},
    ...
  ],
  "findings": ["No join specifications for multi-source space", ...],
  "next_steps": ["Add join specifications to help Genie correctly join your tables", ...],
  "warnings": ["Instructions total 2,500 chars — keep under 2,000", ...],
  "warning_next_steps": ["Restructure text instructions for optimal LLM context usage", ...],
  "scanned_at": "2026-04-08T12:00:00+00:00"
}
```

- **`findings`** 與 **`next_steps`** 來自失敗的檢查——它們會告訴你要處理哪些設定缺口以及處理方式。
- **`warnings`** 與 **`warning_next_steps`** 來自 warning 嚴重性檢查——這些建議不會阻礙成熟度提升。
- 兩個清單最多各包含 8 個項目。

## 建議性警告

除了 12 項評分檢查外，掃描器也會針對邊界情況發出其他警告：

| 條件 | 警告 |
|-----------|---------|
| 欄位描述達 50–80% | 「較高的涵蓋率可提升 SQL 產生準確度」 |
| 未定義欄位同義詞 | 「為縮寫或技術性名稱的欄位新增同義詞」 |
| 文字指示 > 2,000 個字元 | 「保持在 2,000 以下，避免擠出價值較高的 SQL 情境」 |
| 文字指示中含有 SQL 模式 | 「移至範例 SQL 或 SQL Expressions」 |
| 資料來源數量 9–12 | 「資料來源超過 8 個時，考慮拆分成聚焦的 room」 |
| 範例 SQL 為 8–14 個 | 「10–15 個是準確度提升幅度最大的最佳範圍」 |
| 超過 50% 的範例 SQL 缺少 `usage_guidance` | 「新增各範例適用時機的描述」 |
| SQL 片段缺少 measure 或 filter | 「新增缺少的 SQL 片段類型，以取得更完整的涵蓋範圍」 |
| Entity matching 欄位 > 100 | 「接近每個 Agent 120 個的上限」 |
| 具 entity matching 的資料表啟用資料列層級安全性 | 「這些資料表的 entity matching 會以無訊息方式停用」 |

## 與 Auto-Optimize 整合

檢查 11 與 12 會評估最佳化結果。掃描器會同時從兩個來源讀取：

1. **Lakebase** `optimization_runs` 資料表——舊版／簡單的最佳化記錄
2. **GSO Delta 資料表**（`genie_opt_runs`）——Auto-Optimize 管線執行記錄；若 Lakebase 同步資料表不可用，會 fallback 至透過 SP 直接查詢 Delta

掃描器會正規化準確度值（GSO 儲存 0–100，掃描器預期 0.0–1.0），並採用兩個來源中的最高準確度。

只有 GSO 執行的終端狀態會列入計算：`CONVERGED`、`STALLED`、`MAX_ITERATIONS`。進行中或失敗的執行會忽略。

## 持久化

掃描結果會持久化至 Lakebase（資料表：`scan_results`），包含：
- `space_id`, `score`, `maturity`
- `breakdown` (JSONB with full checks, warnings)
- `findings`, `next_steps`
- `scanned_at` timestamp

可透過 `GET /api/spaces/{id}/history` 取得歷史掃描。

## 原始檔

- `backend/services/scanner.py` — 評分引擎
- `backend/routers/spaces.py` — `POST /api/spaces/{id}/scan` 端點
- `backend/services/lakebase.py` — 持久化
- `backend/services/gso_lakebase.py` — 檢查 11–12 的 GSO 執行資料

## 相關文件

- [Auto-Optimize](/docs/features/auto-optimize) — 滿足檢查 11–12 的最佳化管線
- [簡介](/docs/getting-started/introduction) — 掃描器在功能工作流程中的位置
