import json
import uuid
from datetime import datetime, timezone
from typing import Literal, Optional
from langgraph.graph import StateGraph, END
from langchain_core.tools import BaseTool

from app.models.state import AgentState, create_initial_state
from app.agents.planner import planner_agent
from app.agents.researcher import researcher_agent
from app.agents.analyst import analyst_agent
from app.agents.writer import writer_agent
from app.tools.web_search import WebSearchTool
from app.tools.calculator import CalculatorTool
from app.tools.weather import WeatherTool
from app.tools.file_io import FileReadTool, FileWriteTool

from app.config import settings


def create_agent_graph() -> StateGraph:
    tools: list[BaseTool] = [
        WebSearchTool(),
        CalculatorTool(),
        WeatherTool(),
        FileReadTool(),
        FileWriteTool(),
    ]

    workflow = StateGraph(AgentState)

    workflow.add_node("planner", lambda state: _run_agent_step(state, "planner"))
    workflow.add_node("researcher", lambda state: _run_agent_step(state, "researcher"))
    workflow.add_node("analyst", lambda state: _run_agent_step(state, "analyst"))
    workflow.add_node("writer", lambda state: _run_agent_step(state, "writer"))

    workflow.set_entry_point("planner")

    workflow.add_conditional_edges(
        "planner",
        lambda state: "researcher",
        {"researcher": "researcher"},
    )
    workflow.add_conditional_edges(
        "researcher",
        lambda state: "analyst",
        {"analyst": "analyst"},
    )
    workflow.add_conditional_edges(
        "analyst",
        lambda state: "writer",
        {"writer": "writer"},
    )
    workflow.add_conditional_edges(
        "writer",
        lambda state: END,
        {END: END},
    )

    return workflow.compile()


_agent_graph = None


def get_agent_graph() -> StateGraph:
    global _agent_graph
    if _agent_graph is None:
        _agent_graph = create_agent_graph()
    return _agent_graph


async def _run_agent_step(state: AgentState, agent_name: str) -> AgentState:
    state["iteration_count"] = state.get("iteration_count", 0) + 1
    state["status"] = "running"

    tools: list[BaseTool] = [
        WebSearchTool(),
        CalculatorTool(),
        WeatherTool(),
        FileReadTool(),
        FileWriteTool(),
    ]

    if agent_name == "planner":
        return await planner_agent(state, tools)
    elif agent_name == "researcher":
        return await researcher_agent(state, tools)
    elif agent_name == "analyst":
        return await analyst_agent(state, tools)
    elif agent_name == "writer":
        return await writer_agent(state)
    return state


async def run_agent_workflow(
    task: str,
    on_update=None,
    run_id: Optional[str] = None,
) -> AgentState:
    graph = get_agent_graph()
    state = create_initial_state(task, run_id)
    state["status"] = "running"

    agent_names = ["planner", "researcher", "analyst", "writer"]
    agent_display = {
        "planner": "Planner",
        "researcher": "Researcher",
        "analyst": "Analyst",
        "writer": "Writer",
    }

    for agent_name in agent_names:
        state["current_agent"] = agent_display[agent_name]
        if on_update:
            await on_update({
                "type": "agent_start",
                "agent": agent_display[agent_name],
                "state": _sanitize_state(state),
            })

        try:
            state = await _run_agent_step(state, agent_name)
        except Exception as e:
            state["errors"].append(f"{agent_display[agent_name]} error: {str(e)}")
            state["status"] = "failed"
            if on_update:
                await on_update({
                    "type": "agent_error",
                    "agent": agent_display[agent_name],
                    "error": str(e),
                    "state": _sanitize_state(state),
                })
            return state

        if on_update:
            await on_update({
                "type": "agent_complete",
                "agent": agent_display[agent_name],
                "state": _sanitize_state(state),
            })

    state["status"] = "completed" if not state["errors"] else "failed"
    state["current_agent"] = None

    if on_update:
        await on_update({
            "type": "workflow_complete",
            "state": _sanitize_state(state),
        })

    return state


def _sanitize_state(state: AgentState) -> dict:
    return {
        "task": state.get("task", ""),
        "plan": state.get("plan"),
        "research_data": state.get("research_data"),
        "analysis_data": state.get("analysis_data"),
        "final_output": state.get("final_output"),
        "current_agent": state.get("current_agent"),
        "status": state.get("status", "pending"),
        "errors": state.get("errors", []),
        "messages": state.get("messages", [])[-10:],
        "tool_calls": state.get("tool_calls", [])[-10:],
        "run_id": state.get("run_id"),
        "iteration_count": state.get("iteration_count", 0),
    }



