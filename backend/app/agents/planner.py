import re
from datetime import datetime, timezone
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import BaseTool
from app.agents.llm_setup import get_llm
from app.models.state import AgentState


PLANNER_SYSTEM_PROMPT = """You are a **Strategic Planner Agent**. Your role is to analyze complex tasks and break them down into a clear, actionable plan.

**Your Responsibilities:**
1. Analyze the user's task and understand the core objective
2. Identify what information needs to be gathered (research phase)
3. Determine what analysis or computation is needed
4. Outline the final deliverable structure
5. Produce a numbered step-by-step plan

**Output Format:** Provide your plan as a structured markdown document with:
- Objective: Restate the goal
- Research Needs: What information to gather
- Analysis Steps: Any computations or data processing
- Deliverable: Structure of the final output
- Step-by-Step Plan: Numbered steps

Keep your plan concise and actionable. Do NOT include thinking tags."""


def _strip_think_tags(text: str) -> str:
    return re.sub(r'<think>.*?</think>', '', text, flags=re.DOTALL).strip()


async def planner_agent(state: AgentState, tools: list[BaseTool]) -> AgentState:
    llm = get_llm()

    state["current_agent"] = "Planner"
    state["messages"].append({
        "agent_name": "Planner",
        "role": "agent",
        "content": "Analyzing task and creating execution plan...",
        "metadata": None,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    })

    messages = [
        SystemMessage(content=PLANNER_SYSTEM_PROMPT),
        HumanMessage(content=f"Create a detailed execution plan for this task:\n\n{state['task']}"),
    ]

    response = await llm.ainvoke(messages)
    plan = _strip_think_tags(response.content)[:2000]

    state["plan"] = plan
    state["messages"].append({
        "agent_name": "Planner",
        "role": "agent",
        "content": plan,
        "metadata": {"type": "plan"},
        "timestamp": datetime.now(timezone.utc).isoformat(),
    })

    return state
