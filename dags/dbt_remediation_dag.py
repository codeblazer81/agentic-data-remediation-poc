from __future__ import annotations

import subprocess
import traceback
from pathlib import Path

import pendulum
from airflow.decorators import dag, task


DBT_PROJECT_DIR = "/opt/airflow/dbt/agentic_data_remediation_poc"
DBT_PROFILES_DIR = "/home/airflow/.dbt"


def _dbt_cmd(command: str) -> list[str]:
    cmd = ["dbt", command, "--project-dir", DBT_PROJECT_DIR]
    if Path(DBT_PROFILES_DIR).exists():
        cmd.extend(["--profiles-dir", DBT_PROFILES_DIR])
    return cmd


def _run_dbt(command: str) -> None:
    result = subprocess.run(_dbt_cmd(command), capture_output=True, text=True)
    if result.stdout:
        print(result.stdout)
    if result.stderr:
        print(result.stderr)
    if result.returncode != 0:
        raise subprocess.CalledProcessError(result.returncode, result.args)


def trigger_langgraph_agent(context: dict) -> None:
    """Stub callback for LangGraph remediation workflow on dbt test failure."""
    print("=== trigger_langgraph_agent invoked ===")
    print(f"dag_id: {context.get('dag').dag_id if context.get('dag') else None}")
    print(f"task_id: {context.get('task_instance').task_id if context.get('task_instance') else None}")
    print(f"run_id: {context.get('run_id')}")
    print(f"execution_date: {context.get('execution_date')}")
    print(f"log_url: {context.get('task_instance').log_url if context.get('task_instance') else None}")

    exception = context.get("exception")
    if exception:
        print("exception:", repr(exception))
        print("traceback:")
        print("".join(traceback.format_exception(type(exception), exception, exception.__traceback__)))
    else:
        print("No exception object available in context.")

    print("=== end trigger_langgraph_agent ===")


@dag(
    dag_id="dbt_remediation_dag",
    schedule="@daily",
    start_date=pendulum.datetime(2024, 1, 1, tz="UTC"),
    catchup=False,
    tags=["dbt", "remediation"],
)
def dbt_remediation_dag():
    @task(task_id="run_dbt_models")
    def run_dbt_models() -> None:
        _run_dbt("run")

    @task(task_id="test_dbt_models", on_failure_callback=trigger_langgraph_agent)
    def test_dbt_models() -> None:
        _run_dbt("test")

    run_dbt_models() >> test_dbt_models()


dbt_remediation_dag()