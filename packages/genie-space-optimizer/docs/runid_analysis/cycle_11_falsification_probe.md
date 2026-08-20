# 週期 11——否證試探報告

**假設：**手動製作一個 L6 SQL 片段修補程式，編碼該叢集的
`asi_counterfactual_fixes`，即可將目標 qid 從
`ground_truth_correct/no` 翻轉為 `both_correct/yes`。

**重要性：**週期 11 完成閉環，讓我們能夠*驗證*流程正確性，但不會
合成 L6 修補程式。若 Genie 忽略這些原型的 SQL 片段，最佳化器未來的
合成工作就無法提升這些空間的準確率；投資應轉向空間設定或範例問題層。

## 空間與目標 qid

| 空間 | qid | 叢集 | 根本原因 | 反事實 |
|---|---|---|---|---|
| 01f143dfbeec15a3a0e87ced8662f4ed (airline) | gs_024 | H004 | missing_filter | "do not add `PAYMENT_CURRENCY_CD = 'USD'`, do not require IS NOT NULL on payment columns" |
| 01f128aea2c210559cffb663d9c58282 (7NOW) | gs_026 | H002 | plural_top_n_collapse + asset routing | "use `mv_esr_dim_location.zone_vp_name`, return ranked plural results not LIMIT 1" |

## 程序

1. 在 Genie 主控台開啟每個空間。
2. 手動新增 `add_sql_snippet_filter`（airline）或
   `add_sql_snippet_expression`（7NOW），編碼反事實。
3. 對目標 qid 執行單一問題評估（使用
   `gso eval --qids gs_024 --space-id ...`）。
4. 記錄判定結果、裁判推理摘錄，以及片段是否出現在 Genie 的推理追蹤中。

## 結果範本

| 空間 | qid | 試探前判定 | 試探後判定 | 追蹤中可見片段 | 決策 |
|---|---|---|---|---|---|
| airline | gs_024 | ground_truth_correct/no | <fill> | <yes/no> | <build WS / redirect / propagation bug> |
| 7NOW | gs_026 | ground_truth_correct/no | <fill> | <yes/no> | <build WS / redirect / propagation bug> |

## 決策規則

- **任一 qid 翻轉為通過** → 後續週期（12+）有理由建置確定性的 L6 合成。
- **兩者皆未翻轉，但片段在 Genie 追蹤中可見** → Genie 忽略這些原型的
  SQL 片段；後續週期改向空間設定或範例問題層。
- **片段未出現在追蹤中** → 上游傳播錯誤（airline 的
  `text.txt:538` 處出現 `Patched objects: (none)` 警告）；在進行任何
  後續 L6 工作前先修正該問題。

## 稽核

- 試探操作員：<name>
- 日期：<YYYY-MM-DD>
- 試探時間：<minutes>
- 結果：<attached / fill above>
