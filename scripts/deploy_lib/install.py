"""筆記本安裝程式協調邏輯。"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .app_yaml import render_app_yaml
from .apps import (
    deploy_app_from_workspace,
    ensure_app,
    get_app_service_principal,
    patch_app_resources,
    require_successful_deployment,
)
from .config import InstallConfig, InstallResult, LakebaseInfo
from .genie_spaces import optionally_grant_genie_spaces
from .gso_job import ensure_gso_job
from .lakebase import ensure_lakebase
from .uc import ensure_uc_objects_and_grants
from .verify import verify_app_deployment
from .workspace_source import prepare_workspace_source


def _default_status(message: str) -> None:
    print(f"[genie-workbench 安裝] {message}", flush=True)


def get_deployer_user(w) -> str:
    me = w.current_user.me()
    user_name = getattr(me, "user_name", None)
    if user_name:
        return user_name
    emails = getattr(me, "emails", None) or []
    if emails and getattr(emails[0], "value", None):
        return emails[0].value
    raise RuntimeError("無法解析目前的 Databricks 使用者")


def run_install(w, cfg: InstallConfig, status_fn=None) -> dict[str, Any]:
    status = status_fn or _default_status
    cfg = cfg.normalized()
    cfg.validate()

    status("正在解析目前的 Databricks 使用者...")
    deployer_user = get_deployer_user(w)
    status(f"使用部署者：{deployer_user}")

    status(f"正在建立或重用 Databricks App '{cfg.app_name}'...")
    ensure_app(w, cfg)
    status("正在等待應用程式服務主體...")
    sp = get_app_service_principal(w, cfg.app_name)
    app_sp_client_id = sp["client_id"]
    status(f"已解析應用程式服務主體：{app_sp_client_id}")

    status("正在產生工作區原始碼資料夾...")
    source_path = prepare_workspace_source(w, cfg, deployer_user)
    status(f"工作區原始碼已就緒：{source_path}")

    status(f"正在佈建 Unity Catalog 物件於 {cfg.catalog}.{cfg.gso_schema}...")
    uc_verification = ensure_uc_objects_and_grants(w, cfg, app_sp_client_id)
    status("Unity Catalog 物件及權限已處理完成。")

    lakebase: LakebaseInfo | None = None
    if cfg.lakebase_mode != "skip" and cfg.lakebase_instance:
        status(f"正在佈建 Lakebase 專案 '{cfg.lakebase_instance}'...")
        lakebase = ensure_lakebase(w, cfg, app_sp_client_id)
        status(
            "Lakebase 已處理 "
            f"(database={lakebase.database_resource or '未解析'}, grants={lakebase.grants_applied})。"
        )
    else:
        status("跳過 Lakebase 佈建。")

    status("正在上傳 GSO 工作筆記本、建置 wheel 並建立/更新工作...")
    gso_job = ensure_gso_job(w, cfg, app_sp_client_id, deployer_user)
    status(f"GSO 工作已就緒：{gso_job.job_id}")

    status("正在將修補後的 app.yaml 寫入產生的工作區原始碼...")
    render_app_yaml(
        template_path=Path(cfg.repo_root or "") / "app.yaml",
        output_workspace_path=f"{source_path}/app.yaml",
        replacements={
            "WAREHOUSE_ID": cfg.warehouse_id,
            "GSO_CATALOG": cfg.catalog,
            "GSO_JOB_ID": str(gso_job.job_id),
            "LAKEBASE_INSTANCE": cfg.lakebase_instance or "",
            "LLM_MODEL": cfg.llm_model,
            "MLFLOW_EXPERIMENT_ID": cfg.mlflow_experiment_id or "",
        },
        workspace_client=w,
    )

    status("正在設定應用程式範圍及資源...")
    resources_payload = patch_app_resources(w, cfg, lakebase)
    status("正在觸發 Databricks App 部署並等待成功...")
    submitted_deployment = deploy_app_from_workspace(w, cfg.app_name, source_path)
    deployed_app = {"pending_deployment": submitted_deployment}
    deployment = require_successful_deployment(cfg.app_name, deployed_app)

    status("正在處理選擇性 Genie Space 權限授予...")
    genie_spaces_granted = optionally_grant_genie_spaces(w, cfg, app_sp_client_id)
    status(f"已套用 Genie Space 權限授予：{genie_spaces_granted}")

    status("正在驗證部署...")
    verification = verify_app_deployment(w, cfg.app_name, source_path)
    verification["uc_grants"] = uc_verification
    verification["app_resources"] = resources_payload

    result = InstallResult(
        app_name=cfg.app_name,
        app_url=verification.get("app_url"),
        source_path=source_path,
        service_principal_client_id=app_sp_client_id,
        gso_job=gso_job,
        lakebase=lakebase,
        genie_spaces_granted=genie_spaces_granted,
        deployment=deployment or {},
        verification=verification,
    )
    status("安裝流程完成。")
    return result.to_dict()
