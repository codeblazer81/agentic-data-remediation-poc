from __future__ import annotations

from typing import Any
from typing_extensions import TypedDict

from pydantic import TypeAdapter
from langgraph.graph import END, START, StateGraph


class RemediationState(TypedDict):
    """State passed between LangGraph remediation agents."""

    error_logs: list[str]
    snowflake_ddl: str
    proposed_sql_fix: str
    is_compliant: bool


# Pydantic validator for the TypedDict state.
state_adapter = TypeAdapter(RemediationState)


def investigator_agent(state: RemediationState) -> dict[str, Any]:
    """Placeholder investigator node that analyzes failed pipeline logs."""
    logs = state.get("error_logs", [])
    investigation_summary = (
        "-- Investigator summary: identified likely root cause from logs.\n"
        if logs
        else "-- Investigator summary: no logs provided.\n"
    )
    existing_fix = state.get("proposed_sql_fix", "")
    return {"proposed_sql_fix": investigation_summary + existing_fix}


def engineer_agent(state: RemediationState) -> dict[str, Any]:
    """Placeholder engineer node that drafts a SQL/dbt remediation fix."""
    ddl_hint = state.get("snowflake_ddl", "")
    fix = (
        "-- Engineer draft fix\n"
        "-- TODO: Replace with generated SQL/dbt model update based on logs + DDL\n"
        f"-- DDL context length: {len(ddl_hint)}\n"
        "select 1 as placeholder_fix;"
    )
    return {"proposed_sql_fix": fix}


def reviewer_agent(state: RemediationState) -> dict[str, Any]:
    """Placeholder reviewer node for PCI/SOX compliance checks."""
    fix_text = state.get("proposed_sql_fix", "")
    appears_safe = "drop " not in fix_text.lower()
    return {"is_compliant": appears_safe}


def build_remediation_graph():
    """Build and compile the investigator -> engineer -> reviewer workflow."""
    graph = StateGraph(RemediationState)

    graph.add_node("investigator", investigator_agent)
    graph.add_node("engineer", engineer_agent)
    graph.add_node("reviewer", reviewer_agent)

    graph.add_edge(START, "investigator")
    graph.add_edge("investigator", "engineer")
    graph.add_edge("engineer", "reviewer")
    graph.add_edge("reviewer", END)

    return graph.compile()


compiled_remediation_graph = build_remediation_graph()


def invoke_remediation_workflow(initial_state: RemediationState) -> RemediationState:
    """Validate input state and invoke the compiled remediation graph."""
    validated_state = state_adapter.validate_python(initial_state)
    result = compiled_remediation_graph.invoke(validated_state)
    return state_adapter.validate_python(result)


if __name__ == "__main__":
    sample_state: RemediationState = {
        "error_logs": ["dbt test failed: unique constraint violation on stg_transactions"],
        "snowflake_ddl": "create table stg_transactions (id int, amount number(10,2));",
        "proposed_sql_fix": "",
        "is_compliant": False,
    }

    final_state = invoke_remediation_workflow(sample_state)
    print(final_state)
