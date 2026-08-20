# 封存筆記本

這些筆記本**不屬於目前啟用的 6 任務最佳化 DAG**，也**不會上傳至
Databricks 工作區**。保留它們僅供歷史參考或手動臨時測試。

## 內容

| 檔案 | 說明 |
|------|------|
| `run_optimization.py` | 在單一程序中執行整個最佳化管道的舊版單任務筆記本。已由 6 任務 DAG 取代（`run_preflight` → `run_baseline` → `run_enrichment` → `run_lever_loop` → `run_finalize` → `run_deploy`）。 |
