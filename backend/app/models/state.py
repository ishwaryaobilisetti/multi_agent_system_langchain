from typing import TypedDict, List, Optional, Any
from datetime import datetime, timezone


class ToolCallEvent(TypedDict, total=False):
    agent_name: str
    tool_name: str
    input_params: dict
    output_result: str
    error_message: Optional[str]
    duration_ms: Optional[str]
    timestamp: str


class AgentMessageEvent(TypedDict, total=False):
    agent_name: str
    role: str
    content: str
    metadata: Optional[dict]
    timestamp: str


class AgentState(TypedDict):
    task: str
    plan: Optional[str]
    research_data: Optional[str]
    analysis_data: Optional[str]
    draft_content: Optional[str]
    final_output: Optional[str]
    messages: List[AgentMessageEvent]
    tool_calls: List[ToolCallEvent]
    current_agent: Optional[str]
    errors: List[str]
    status: str
    run_id: Optional[str]
    iteration_count: int


def create_initial_state(task: str, run_id: Optional[str] = None) -> AgentState:
    return AgentState(
        task=task,
        plan=None,
        research_data=None,
        analysis_data=None,
        draft_content=None,
        final_output=None,
        messages=[],
        tool_calls=[],
        current_agent=None,
        errors=[],
        status="pending",
        run_id=run_id,
        iteration_count=0,
    )
