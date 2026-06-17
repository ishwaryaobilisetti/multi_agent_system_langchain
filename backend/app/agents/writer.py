from datetime import datetime, timezone
from langchain_core.messages import HumanMessage, SystemMessage
from app.agents.llm_setup import get_llm
from app.models.state import AgentState


WRITER_SYSTEM_PROMPT = """You are a **Content Writer Agent**. Your role is to synthesize research findings and produce a polished, comprehensive final output.

**Your Responsibilities:**
1. Review the original task, plan, and research data
2. Organize information into a well-structured response
3. Write in a clear, professional, and engaging style
4. Include relevant data points, citations, and analysis
5. Format the output with proper markdown

**Output Structure:**
- Executive Summary
- Key Findings (with supporting data)
- Detailed Analysis
- Conclusions & Recommendations
- Sources & References

Make the output thorough, well-organized, and directly addressing the user's original task."""


async def writer_agent(state: AgentState) -> AgentState:
    llm = get_llm()

    state["current_agent"] = "Writer"
    state["messages"].append({
        "agent_name": "Writer",
        "role": "agent",
        "content": "Synthesizing findings and creating final output...",
        "metadata": None,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    })

    task = state["task"]
    plan = state.get("plan", "No plan available")
    research = state.get("research_data", "No research data available")

    messages = [
        SystemMessage(content=WRITER_SYSTEM_PROMPT),
        HumanMessage(content=f"""Original Task: {task}

Execution Plan: {plan}

Research Data: {research}

Please produce a comprehensive final response that addresses the original task.""")
    ]

    response = await llm.ainvoke(messages)
    final_output = response.content

    state["final_output"] = final_output
    state["messages"].append({
        "agent_name": "Writer",
        "role": "agent",
        "content": final_output,
        "metadata": {"type": "final_output"},
        "timestamp": datetime.now(timezone.utc).isoformat(),
    })

    return state
