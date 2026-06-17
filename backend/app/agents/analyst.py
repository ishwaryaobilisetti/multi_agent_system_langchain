import json
from datetime import datetime, timezone
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import BaseTool
from app.agents.llm_setup import get_llm
from app.models.state import AgentState


ANALYST_SYSTEM_PROMPT = """You are a **Data Analyst Agent**. Your role is to analyze research data, perform computations, and derive insights.

**Your Responsibilities:**
1. Analyze research data for patterns and trends
2. Use the calculator tool for numerical computations
3. Validate data quality and flag inconsistencies
4. Produce structured analysis with data visualizations (in text)
5. Provide actionable insights based on the data

Always use the calculator tool when numerical analysis is needed. Do not guess numbers."""


async def analyst_agent(state: AgentState, tools: list[BaseTool]) -> AgentState:
    llm = get_llm()
    tool_map = {tool.name: tool for tool in tools}

    state["current_agent"] = "Analyst"
    state["messages"].append({
        "agent_name": "Analyst",
        "role": "agent",
        "content": "Analyzing research data...",
        "metadata": None,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    })

    llm_with_tools = llm.bind_tools(tools)

    research = state.get("research_data", "No research data available")
    messages = [
        SystemMessage(content=ANALYST_SYSTEM_PROMPT),
        HumanMessage(content=f"""Analyze the following research data using the available tools.

Research Data: {research}

Perform relevant calculations, validate data, and produce a structured analysis.""")
    ]

    max_iterations = 4
    for iteration in range(max_iterations):
        response = await llm_with_tools.ainvoke(messages)
        messages.append(response)

        if not response.tool_calls:
            break

        for tool_call in response.tool_calls:
            tool_name = tool_call["name"]
            tool_args = tool_call["args"]
            call_id = tool_call.get("id", "")

            state["messages"].append({
                "agent_name": "Analyst",
                "role": "tool",
                "content": f"Calling tool: {tool_name}({json.dumps(tool_args)})",
                "metadata": {"tool_call_id": call_id},
                "timestamp": datetime.now(timezone.utc).isoformat(),
            })

            tool = tool_map.get(tool_name)
            if tool:
                try:
                    result = await tool._run_async(**tool_args) if hasattr(tool, '_run_async') else tool._run(**tool_args)
                    state["tool_calls"].append({
                        "agent_name": "Analyst",
                        "tool_name": tool_name,
                        "input_params": tool_args,
                        "output_result": result,
                        "error_message": None,
                        "duration_ms": None,
                        "timestamp": datetime.now(timezone.utc).isoformat(),
                    })
                    messages.append(ToolMessage(content=result, tool_call_id=call_id))
                except Exception as e:
                    error_msg = f"Tool {tool_name} error: {str(e)}"
                    messages.append(ToolMessage(content=f"Error: {error_msg}", tool_call_id=call_id))
            else:
                messages.append(ToolMessage(content=f"Unknown tool: {tool_name}", tool_call_id=call_id))

    state["analysis_data"] = messages[-1].content if isinstance(messages[-1].content, str) else str(messages[-1].content)
    state["messages"].append({
        "agent_name": "Analyst",
        "role": "agent",
        "content": state["analysis_data"],
        "metadata": {"type": "analysis"},
        "timestamp": datetime.now(timezone.utc).isoformat(),
    })

    return state



