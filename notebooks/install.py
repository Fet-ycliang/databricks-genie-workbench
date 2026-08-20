# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "5"
# dependencies = [
#   "databricks-sdk==0.102.0",
#   "pyyaml==6.0.3",
#   "\"psycopg[binary]==3.3.3\"",
#   "hatchling==1.29.0",
#   "uv-dynamic-versioning==0.13.0",
# ]
# ///
# MAGIC %md
# MAGIC # Genie Workbench 筆記本安裝程式
# MAGIC
# MAGIC **必要運算環境：** 請將此筆記本連接至 **Databricks Serverless Environment v5**。安裝程式需要 Python 3.11+ 及工作區原生 Databricks SDK 認證。
# MAGIC
# MAGIC **必要的工作區預覽/設定：** 必須啟用 Databricks Apps、**Databricks Apps 代理使用者授權**（公開預覽）及 **Managed MLflow Prompt Registry**（Beta）。工作區管理員可從 Databricks **Previews** 頁面管理預覽功能開關。
# MAGIC
# MAGIC **選用：** 建議啟用 Lakebase Autoscaling 以支援持久化應用程式狀態。僅在可接受暫時性記憶體內狀態時，才將 `lakebase_mode` 設為 `skip`。

# COMMAND ----------

# MAGIC %pip install databricks-sdk==0.102.0 pyyaml==6.0.3 "psycopg[binary]==3.3.3" hatchling==1.29.0 uv-dynamic-versioning==0.13.0

# COMMAND ----------

dbutils.library.restartPython()

# COMMAND ----------

from pathlib import Path
import sys


def path_exists(path: Path) -> bool:
    try:
        return path.exists()
    except OSError:
        # Databricks 工作區路徑在探測 Git 資料夾中不存在的兄弟路徑時，
        # 可能會拋出 PermissionError。
        return False


def find_repo_root(start: Path) -> Path:
    try:
        current = start.resolve()
    except OSError:
        current = start.absolute()
    for candidate in [current, *current.parents]:
        if path_exists(candidate / "app.yaml") and path_exists(candidate / "pyproject.toml"):
            return candidate
    raise RuntimeError("Could not locate repo root containing app.yaml and pyproject.toml")


repo_root = find_repo_root(Path.cwd())
for path in [
    repo_root,
    repo_root / "packages" / "genie-space-optimizer" / "src",
]:
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

print(f"Repo root: {repo_root}")

# COMMAND ----------

dbutils.widgets.text("app_name", "genie-workbench")
dbutils.widgets.text("catalog", "genie_prod_catalog")
dbutils.widgets.text("warehouse_id", "d432f32ff665fc73")
dbutils.widgets.dropdown("lakebase_mode", "create", ["create", "existing", "skip"])
dbutils.widgets.text("lakebase_project_name", "genie-workbench")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 執行安裝程式之前
# MAGIC
# MAGIC 請手動確認以下工作區先決條件：
# MAGIC
# MAGIC - [ ] 筆記本已連接至 **Databricks Serverless Environment v5**。
# MAGIC - [ ] 此工作區已啟用 **Databricks Apps**。
# MAGIC - [ ] 已啟用 **Databricks Apps 代理使用者授權**（公開預覽）。
# MAGIC - [ ] 已啟用 **Managed MLflow Prompt Registry**（Beta）。
# MAGIC - [ ] 所選的 SQL Warehouse 存在，且您具有 `CAN_USE` 權限。
# MAGIC - [ ] 所選的 Unity Catalog 存在，且您可以建立/使用目標 Schema。
# MAGIC - [ ] 若 `lakebase_mode` 非 `skip`，則 Lakebase Autoscaling 已可用。

# COMMAND ----------

from datetime import datetime
import importlib

from databricks.sdk import WorkspaceClient

import scripts.deploy_lib.app_yaml
import scripts.deploy_lib.apps
import scripts.deploy_lib.config
import scripts.deploy_lib.genie_spaces
import scripts.deploy_lib.gso_job
import scripts.deploy_lib.install
import scripts.deploy_lib.lakebase
import scripts.deploy_lib.uc
import scripts.deploy_lib.verify
import scripts.deploy_lib.workspace_source

for module in [
    scripts.deploy_lib.workspace_source,
    scripts.deploy_lib.app_yaml,
    scripts.deploy_lib.apps,
    scripts.deploy_lib.config,
    scripts.deploy_lib.genie_spaces,
    scripts.deploy_lib.lakebase,
    scripts.deploy_lib.uc,
    scripts.deploy_lib.verify,
    scripts.deploy_lib.gso_job,
    scripts.deploy_lib.install,
]:
    importlib.reload(module)

from scripts.deploy_lib.config import InstallConfig
from scripts.deploy_lib.install import run_install


def notebook_status(message: str) -> None:
    line = f"[{datetime.now().strftime('%H:%M:%S')}] {message}"
    print(f"[genie-workbench 安裝] {line}", flush=True)


app_name = dbutils.widgets.get("app_name").strip()
lakebase_mode = dbutils.widgets.get("lakebase_mode").strip()
explicit_lakebase = dbutils.widgets.get("lakebase_project_name").strip()

if lakebase_mode == "skip":
    lakebase_instance = None
elif explicit_lakebase:
    lakebase_instance = explicit_lakebase
else:
    lakebase_instance = f"{app_name}-lakebase"

cfg = InstallConfig(
    app_name=app_name,
    catalog=dbutils.widgets.get("catalog").strip(),
    warehouse_id=dbutils.widgets.get("warehouse_id").strip(),
    mlflow_experiment_id=None,
    lakebase_mode=lakebase_mode,
    lakebase_instance=lakebase_instance,
    repo_root=str(repo_root),
    grant_genie_spaces=True,
)

w = WorkspaceClient()
notebook_status("開始執行 Genie Workbench 筆記本安裝")
result = run_install(w, cfg, status_fn=notebook_status)
notebook_status("筆記本安裝完成")
result