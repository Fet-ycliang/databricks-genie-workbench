# Changelog — genie-space-optimizer

所有 GSO 套件的重要變更都應記錄於此。本檔案遵循
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/)。套件版本會由 git
標籤動態產生（`uv-dynamic-versioning`），因此這裡依發布版本分組，而非
使用明確的版本號。

## [未發布]

### 新增——IQ Scan 整合（Epic #179）

- **`iq_scan/` 子套件**——將 `calculate_score` 與輔助項目
  （`get_maturity_label`、`_check`、`_SQL_IN_TEXT_RE`、`CONFIG_CHECK_COUNT`）
  從 `backend/services/scanner.py` 移至 `iq_scan/scoring.py`，讓最佳化器能在
  不依賴 `backend.services.lakebase` 的情況下匯入評分功能。後端掃描器現在
  是重新匯出這些符號的薄包裝器。
- **`optimization/scan_snapshots.py`**——新增 UC Delta 資料表
  `genie_opt_scan_snapshots`，以及以 `(run_id, phase)` 為冪等鍵的
  `write_scan_snapshot` 寫入器；另提供供 harness 鉤子使用的
  `run_postflight_scan` 輔助函式。
- **`common/config.py`**——新增 `TABLE_SCAN_SNAPSHOTS` 常數，以及將失敗的
  IQ Scan 檢查對應至建議最佳化槓桿的 `SCAN_CHECK_TO_LEVERS` 映射。
- **`optimization/preflight.py`**——新增 `preflight_run_iq_scan` 子步驟，
  插入 `preflight_fetch_config` 與 `preflight_collect_uc_metadata` 之間。
  檢查 1（資料來源存在）會硬性阻擋；檢查 10（至少 10 個基準問題）只發出
  警告（`MIN_VALID_BENCHMARKS` 仍是權威閘門）；持久化
  `phase='preflight'` 快照，並為策略家輸出精簡的四訊號摘要。
  此功能由 `GSO_ENABLE_IQ_SCAN_PREFLIGHT` 旗標控制（預設 `false`）。
- **`optimization/optimizer.py`**——新增 `_format_iq_scan_findings` 輔助
  函式，將第 14 個上下文區塊（`iq_scan_findings`）串入
  `_build_context_data` 與 `_call_llm_for_adaptive_strategy`，並在
  `_RANK_TIEBREAK_THRESHOLD = 1.0` 範圍內，於 `rank_clusters` 中加入
  `recommended_levers` 平手決勝。此功能由 `GSO_ENABLE_IQ_SCAN_STRATEGIST`
  旗標控制（預設 `false`）。
- **`optimization/harness.py`**——將 `iq_scan_recommended_levers` 與
  `iq_scan_summary` 從 `_run_preflight` 經由 `_run_lever_loop` 傳遞至
  `rank_clusters` 與 `_call_llm_for_adaptive_strategy`。在每次終端狀態寫入
  （CONVERGED / STALLED / MAX_ITERATIONS）前觸發 `run_postflight_scan`。
  採用軟失敗策略，postflight scan 永遠不會阻擋終端狀態寫入。
- **`ui/components/how-it-works/stages/FailureAnalysisStage.tsx`**——在
  策略家上下文區塊網格中新增第 14 個區塊卡片（`iq_scan_findings`）。

### 修正

- **具備 RLS 感知的實體比對**：在 `optimization/applier.py`
  （`auto_apply_prompt_matching`）中新增 `_table_has_rls` /
  `_column_has_rls` 輔助函式，用於偵測資料表與欄位層級的資料列安全性或
  欄位遮罩治理。對於平台本來就會靜默停用 `enable_entity_matching` 的受
  治理欄位，略過該設定；在適用時仍會套用 `enable_format_assistance`。
  每個略過的欄位都會以 INFO 記錄。此行為與 IQ Scan 的 RLS 警告一致。

### 推出序列

四階段旗標切換（完整背景請參閱 `AGENTS.md` →「IQ Scan 整合」）：

1. **發布 N。** 7 個 PR 全部合併；兩個旗標預設為 `false`，不會有使用者
   可見的變更。
2. **發布 N+1。** 觀察 `PREFLIGHT_IQ_SCAN_COMPLETE` 階段耗時至少 1 週後，
   將 `GSO_ENABLE_IQ_SCAN_PREFLIGHT=true` 設為預設值。開始填入掃描快照。
3. **發布 N+2。** 完成 A/B 驗證後，將
   `GSO_ENABLE_IQ_SCAN_STRATEGIST=true` 設為預設值。策略家會使用新的上下文
   區塊，`rank_clusters` 的平手決勝也會啟用。
4. **發布 N+3。** 完全移除旗標。
