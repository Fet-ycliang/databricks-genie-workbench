# 附錄C——參考資料

本附錄收集了內部文件,程式碼主錨,以及支援檔案集的外部引用.

## 內部文件

### 工作區一級

- [`docs/archives/00-index.md`](../../../../../docs/archives/00-index.md)——再根文獻樞紐.
- [`docs/archives/07-auto-optimize.md`](../../../../../docs/archives/07-auto-optimize.md)——運營商層面對Workbench應用中自動最佳化功能的綜述.
- [`docs/archives/03-authentication-and-permissions.md`](../../../../../docs/archives/03-authentication-and-permissions.md) — OBO+ 部署所相依的SP雙認證模型。
- [`docs/archives/04-create-agent.md`](../../../../../docs/archives/04-create-agent.md)——建立生成空格的代理流GSO最佳化。
- [`docs/archives/gsl-instruction-schema.md`](../../../../../docs/archives/gsl-instruction-schema.md)——短期GSL教學計劃;Lever 5必須遵守。
- [`docs/archives/appendices/A-api-reference.md`](../../../../../docs/archives/appendices/A-api-reference.md) — API用於 Workbench 後端的參考。

### 套件級別

- [`packages/genie-space-optimizer/AGENTS.md`](../../../AGENTS.md)- 包式變異物和Bug #1–#4歷史
- [`packages/genie-space-optimizer/docs/`](../..)從本集參考的歷史計畫和驗屍結果:
  - `2026-05-03-gso-run-output-contract-plan.md`——舟曲執行輸出合同設計.
  - `2026-05-04-cycle-5-process-spine-plan.md`——11級工藝脊柱引入.
  - `2026-05-04-terminal-success-transcript-override-plan.md`操作員記錄處理成功路徑。
  - `2026-05-04-journey-validation-successful-ag-plan.md`——成功開展動作組行程驗證.

## 程式碼鎖定器(與附錄A的交叉連結)

關於從編號檔案引用的每個概念到檔案對映,參見[附錄A——程式碼地圖](A-code-map.md)。重點:

- 管道定義 :[`databricks.yml`](../../../databricks.yml)
- 管絃樂:[`optimization/harness.py`](../../../src/genie_space_optimizer/optimization/harness.py)
- 加工脊椎+徑流量合同:[`optimization/run_output_contract.py`](../../../src/genie_space_optimizer/optimization/run_output_contract.py), [`optimization/stages/_registry.py`](../../../src/genie_space_optimizer/optimization/stages/_registry.py)
- 評價+分數:[`optimization/evaluation.py`](../../../src/genie_space_optimizer/optimization/evaluation.py), [`optimization/scorers/__init__.py`](../../../src/genie_space_optimizer/optimization/scorers/__init__.py)
- RCA+ 戰略:[`optimization/rca.py`](../../../src/genie_space_optimizer/optimization/rca.py), [`optimization/rca_execution.py`](../../../src/genie_space_optimizer/optimization/rca_execution.py), [`optimization/optimizer.py`](../../../src/genie_space_optimizer/optimization/optimizer.py)
- 補丁+接受:[`optimization/applier.py`](../../../src/genie_space_optimizer/optimization/applier.py), [`optimization/control_plane.py`](../../../src/genie_space_optimizer/optimization/control_plane.py), [`optimization/acceptance_policy.py`](../../../src/genie_space_optimizer/optimization/acceptance_policy.py)
- 萊弗斯:`LEVER_NAMES`輸入[`common/config.py`](../../../src/genie_space_optimizer/common/config.py);提案階段[`optimization/stages/proposals.py`](../../../src/genie_space_optimizer/optimization/stages/proposals.py)[`optimization/proposal_grounding.py`](../../../src/genie_space_optimizer/optimization/proposal_grounding.py)
- 交叉部署 :[`jobs/run_cross_env_deploy.py`](../../../src/genie_space_optimizer/jobs/run_cross_env_deploy.py)
- Phase H+ 文物錨:[`optimization/phase_h_anchor.py`](../../../src/genie_space_optimizer/optimization/phase_h_anchor.py), [`tools/mlflow_artifact_anchor.py`](../../../src/genie_space_optimizer/tools/mlflow_artifact_anchor.py)

## 外部參考文獻

### Databricks

- [Genie對話API — `serialized_space`欄位](https://docs.databricks.com/aws/en/genie/conversation-api#understanding-the-serialized_space-field)——權威.Genie Space計劃
- [Genie對話API——審定規則.](https://docs.databricks.com/aws/en/genie/conversation-api#validation-rules-for-serialized_space)——ID格式,排序,獨特性,尺寸限制.
- [Genie最佳做法](https://docs.databricks.com/aws/en/genie/best-practices)- 表格選擇、說明、SQL片斷
- [Unity Catalog度量檢視](https://docs.databricks.com/aws/en/data-warehousing/sql/metric-views.html) — Lever 2基質.
- [Databricks資產庫](https://docs.databricks.com/aws/en/dev-tools/bundles/) — DAB使用的框架`databricks.yml`.

### MLflow (蓋亞那)

- [MLflowGenAI 概覽](https://mlflow.org/docs/latest/genai/)——頂級介紹.
- [`mlflow.genai.evaluate`](https://mlflow.org/docs/latest/python_api/mlflow.genai.html#mlflow.genai.evaluate)- 使用評價切入點`run_evaluation`.
- [`mlflow.genai.datasets`](https://mlflow.org/docs/latest/python_api/mlflow.genai.html#mlflow.genai.datasets)——統一控制管理的評價資料集.
- [`@mlflow.trace`](https://mlflow.org/docs/latest/llms/tracing/)- 微量裝飾器套件Genie Space引證.
- [`mlflow.log_feedback`](https://mlflow.org/docs/latest/python_api/mlflow.html#mlflow.log_feedback)——微量反饋.API.
- [自定義計分符](https://mlflow.org/docs/latest/llms/scorers/) — `@scorer`使用的圖案`make_all_scorers`.
- [MLflow模型——記錄模型](https://mlflow.org/docs/latest/models.html)——版本原始,用於被接受的候選人和冠軍晉級.
- [GenAI 審查會議](https://mlflow.org/docs/latest/genai/)最後階段的審查經驗。

### 啟發性參考材料

- `building-genai-apps-with-mlflow.md`和`building-genai-apps-with-mlflow.html` (輸入`~/Projects/Genie_Space_Optimizer/docs/`)——敘事靈感.MLflow故事和互動HTML美學

## 如何選擇此 Doc 集

在向利害相關者引用某一節時,使用路徑字首名稱,例如.`optimizer-process-design/04-lever-loop-rca-process-spine.md#stage-9—acceptance--rollback`錨定點源於標題;GitHub/Cursor{\fn華文楷體\fs20\bord1\shad1\1cHE0E0E0\2cH000000}馬剋落的製造者們敬重他們

## 版本註釋

最佳化器正在演變;此文件設定了目標GSO截至文件編寫日期的程式碼庫。當程式碼庫更改時:

- 檔案路徑引用[附錄A](A-code-map.md)首先要更新。
- `PROCESS_STAGE_ORDER`輸入[`run_output_contract.py`](../../../src/genie_space_optimizer/optimization/run_output_contract.py)如果改變的話,[04 — 低溫迴圈](../04-lever-loop-rca-process-spine.md)需要鎖定更新 。
- `LEVER_NAMES`輸入[`common/config.py`](../../../src/genie_space_optimizer/common/config.py)是警犬操縱桿名冊——如果它改變,[05 — 六列弗](../05-six-optimization-levers.md)需要更新。
