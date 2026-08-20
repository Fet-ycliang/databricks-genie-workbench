# 燃盡帳本


## 週期 11 不變量投影——延後項目

- 在執行結束時，為 I6 投影 `manifest.declared_paths` / `manifest.materialized_paths`（Phase H 成果完整性工作）。
- 在執行結束時，為 I5 投影 `replay_validation`（重播有效性 Phase A 工作）。
- 在執行結束時，為 I8 投影 `final_iteration_journey_hard_qids`（旅程帳本 Phase A 工作）。
- 預設維持嚴格模式：在連續兩次重播產生零個非預期違反之前，讓 `loop_invariants_strict()` 保持 False。


## P0 窄幅結構回退（分支 A）——重新試跑退出條件

試跑環境：`GSO_L6_NARROW_REPLACEMENT_FOR_EXPRESSION=1`、
`GSO_L6_NARROW_REPLACEMENT_PATCH_AWARE=1`（已啟用）。

重播錨點：`tests/replay/fixtures/run_809960554692716_3b050ec5_pre_p0_fix.json`。

若符合下列任一條件，則試跑成功：

1. 重新試跑逐字稿包含至少 1 個 `GSO_NARROW_REPLACEMENT_SYNTHESIZED_V1`
   標記，且第 1 次迭代的 `target_fixed_qids` 包含
   `7now_delivery_analytics_space_gs_026`。
2. 重新試跑逐字稿包含至少 1 筆 `INVARIANT_VIOLATION` 決策
   記錄（I3 / I4 / I7），並指出下一個具體修正形狀。

結果（1）會關閉 H002 複數 Top-N 目標；結果（2）會指出下一個
P0/P1/P2 週期。若試跑兩者皆未達成，則視為回歸，並還原旗標切換。
