# 附錄A——程式碼地圖

本附錄列出了文件集中每個概念背後的真實原始檔。當您需要驗證程式碼中的行為或擴充套件最佳化器時使用它。

> 除非另有說明,所有路徑都與雷波根相對.

## 管道定義

|概念|檔案|
|--------|------|
|六點任務DAG (職務定義、任務切入點、相依性) | [`packages/genie-space-optimizer/databricks.yml`](../../../databricks.yml) |
|就業入境點| [`packages/genie-space-optimizer/src/genie_space_optimizer/jobs/`](../../../src/genie_space_optimizer/jobs/) |
|交叉部署任務| [`packages/genie-space-optimizer/src/genie_space_optimizer/jobs/run_cross_env_deploy.py`](../../../src/genie_space_optimizer/jobs/run_cross_env_deploy.py) |
|脫脂工作| [`packages/genie-space-optimizer/src/genie_space_optimizer/jobs/run_lever_loop.py`](../../../src/genie_space_optimizer/jobs/run_lever_loop.py) |

## 管絃樂

|概念|函式|檔案|
|---------|----------|------|
|管道管絃樂手| `optimize_genie_space` | [`optimization/harness.py`](../../../src/genie_space_optimizer/optimization/harness.py) |
|試跑前| `_run_preflight` | `optimization/harness.py` |
|基線| `_run_baseline` | `optimization/harness.py` |
|濃縮| `_run_enrichment` | `optimization/harness.py` |
|迴圈| `_run_lever_loop`, `_resume_lever_loop` | `optimization/harness.py` |
|最後敲定| `_run_finalize` | `optimization/harness.py` |
|部署驗證| `deploy_check` | `optimization/harness.py` |
|部署適用| `deploy_execute` | `optimization/harness.py` |
|反射條目| `_build_reflection_entry` | `optimization/harness.py` |

## 程序spine

|概念|檔案|
|---------|------|
|內部階段登記冊(9級流程中的命令) | [`optimization/stages/_registry.py`](../../../src/genie_space_optimizer/optimization/stages/_registry.py) |
|11級流程訂單| `PROCESS_STAGE_ORDER`輸入[`optimization/run_output_contract.py`](../../../src/genie_space_optimizer/optimization/run_output_contract.py) |
|執行產出合同核查| [`optimization/run_output_contract.py`](../../../src/genie_space_optimizer/optimization/run_output_contract.py) |
|Bundle root + 文物路徑建置器| [`optimization/run_output_contract.py`](../../../src/genie_space_optimizer/optimization/run_output_contract.py) |

## 試跑前助手

|概念|函式|檔案|
|---------|----------|------|
|獲取空間配置| `preflight_fetch_config` | [`optimization/preflight.py`](../../../src/genie_space_optimizer/optimization/preflight.py) |
|執行 IQ 掃描| `preflight_run_iq_scan` | `optimization/preflight.py` |
|收集 UC 後設資料| `preflight_collect_uc_metadata` | `optimization/preflight.py` |
|生成/更新基準| `preflight_generate_benchmarks` | `optimization/preflight.py` |

## 評價與評分

|概念|函式/物件|檔案|
|---------|-------------------|------|
|評價切入點| `run_evaluation` | [`optimization/evaluation.py`](../../../src/genie_space_optimizer/optimization/evaluation.py) |
|可重複性評價員| `run_repeatability_evaluation` | `optimization/evaluation.py` |
|重試處理| `_run_evaluate_with_retries` | `optimization/evaluation.py` |
|追蹤關卡反饋| `log_gate_feedback_on_traces` | `optimization/evaluation.py` |
|追蹤級戰略反饋| `log_asi_feedback_on_traces` | `optimization/evaluation.py` |
|分數構成(預設面板) | `make_all_scorers` | [`optimization/scorers/__init__.py`](../../../src/genie_space_optimizer/optimization/scorers/__init__.py) |
|重複計分器| `make_repeatability_scorers` | `optimization/scorers/__init__.py` |

## RCA戰略、接受

|概念|函式|檔案|
|---------|----------|------|
|建置RCA分類賬| `build_rca_ledger` | [`optimization/rca.py`](../../../src/genie_space_optimizer/optimization/rca.py) |
| RCA執行計劃| `build_rca_execution_plans` | [`optimization/rca_execution.py`](../../../src/genie_space_optimizer/optimization/rca_execution.py) |
|叢集失敗| `cluster_failures` | [`optimization/optimizer.py`](../../../src/genie_space_optimizer/optimization/optimizer.py) |
|等級叢集| `rank_clusters` | `optimization/optimizer.py` |
|適應戰略LLM電話| `_call_llm_for_adaptive_strategy` | `optimization/optimizer.py` |
|戰略的翻譯| `generate_proposals_from_strategy` | `optimization/optimizer.py` |
|控制飛機的接收| `decide_control_plane_acceptance` | [`optimization/control_plane.py`](../../../src/genie_space_optimizer/optimization/control_plane.py) |
|接受政策| `decide_acceptance` | [`optimization/acceptance_policy.py`](../../../src/genie_space_optimizer/optimization/acceptance_policy.py) |

## 補丁

|概念|函式|檔案|
|---------|----------|------|
|建議-補丁操作| `proposals_to_patches` | [`optimization/applier.py`](../../../src/genie_space_optimizer/optimization/applier.py) |
|應用補丁集| `apply_patch_set` | `optimization/applier.py` |
|倒轉| `rollback` | `optimization/applier.py` |
|交叉env 配置補丁| `patch_space_config` | [`jobs/run_cross_env_deploy.py`](../../../src/genie_space_optimizer/jobs/run_cross_env_deploy.py) |

## 列弗和配置

|概念|符號|檔案|
|---------|--------|------|
|木製槓桿名稱| `LEVER_NAMES` | [`common/config.py`](../../../src/genie_space_optimizer/common/config.py) |
|建議階段(提出槓桿建議的地方) |階段模組| [`optimization/stages/proposals.py`](../../../src/genie_space_optimizer/optimization/stages/proposals.py) |
|提案擱淺+安全性|地面模組| [`optimization/proposal_grounding.py`](../../../src/genie_space_optimizer/optimization/proposal_grounding.py) |
| Phase H鎖定|死後捆綁錨| [`optimization/phase_h_anchor.py`](../../../src/genie_space_optimizer/optimization/phase_h_anchor.py) |
| MLflow文物錨|死後上傳| [`tools/mlflow_artifact_anchor.py`](../../../src/genie_space_optimizer/tools/mlflow_artifact_anchor.py) |

## 備註測試

|概念|檔案|
|---------|------|
|Lever -loop 漂亮列印的整合測試| [`tests/integration/test_lever_loop_pretty_print.py`](../../../tests/integration/test_lever_loop_pretty_print.py) |
|使用漂亮的指紋返回| [`tests/unit/test_harness_pretty_print_return.py`](../../../tests/unit/test_harness_pretty_print_return.py) |
| MLflow文物錨地測試| [`tests/unit/test_mlflow_artifact_anchor.py`](../../../tests/unit/test_mlflow_artifact_anchor.py) |
| Phase H錨單位測試| [`tests/unit/test_phase_h_anchor.py`](../../../tests/unit/test_phase_h_anchor.py) |

## 如何在此序列中讀取程式碼

如果你是新來的GSO想要親身體驗一下:

1. [`databricks.yml`](../../../databricks.yml)——見六項任務及其`depends_on`鏈條。
2. [`optimization/harness.py`](../../../src/genie_space_optimizer/optimization/harness.py)——讀`optimize_genie_space`然後分別`_run_*`上下幫手
3. [`optimization/run_output_contract.py`](../../../src/genie_space_optimizer/optimization/run_output_contract.py)-見`PROCESS_STAGE_ORDER`和捆綁的道路。
4. [`optimization/stages/_registry.py`](../../../src/genie_space_optimizer/optimization/stages/_registry.py)——見每個階段的工藝階段拖拉和工藝品合同.
5. [`optimization/evaluation.py`](../../../src/genie_space_optimizer/optimization/evaluation.py)——見如何稱呼評價.
6. [`optimization/scorers/__init__.py`](../../../src/genie_space_optimizer/optimization/scorers/__init__.py)見計分板.
7. [`optimization/rca.py`](../../../src/genie_space_optimizer/optimization/rca.py)和[`rca_execution.py`](../../../src/genie_space_optimizer/optimization/rca_execution.py)- 看到沒?RCA細節。
8. [`optimization/optimizer.py`](../../../src/genie_space_optimizer/optimization/optimizer.py)——參見群集,戰略家號召,以及提案生成.
9. [`optimization/applier.py`](../../../src/genie_space_optimizer/optimization/applier.py)——看補丁如何應用和回滾.
10. [`optimization/acceptance_policy.py`](../../../src/genie_space_optimizer/optimization/acceptance_policy.py)見接受標準。
11. [`jobs/run_cross_env_deploy.py`](../../../src/genie_space_optimizer/jobs/run_cross_env_deploy.py)——參見跨工作空間推廣.

此線性路徑對映了上述文件中概念的出現序列.
