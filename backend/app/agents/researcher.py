import json
from datetime import datetime, timezone
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import BaseTool
from app.agents.llm_setup import get_llm
from app.models.state import AgentState


RESEARCHER_SYSTEM_PROMPT = """You are a **Web Researcher Agent**. Your role is to gather comprehensive information from the web to support the task.

**Your Responsibilities:**
1. Use the web_search tool to find relevant information
2. Use the calculator tool for any numerical analysis
3. Use the weather tool if weather data is needed
4. Synthesize findings into a coherent research summary
5. Always cite your sources

**Rules:**
- Always use tools to get real data - never make up information
- If a tool fails, try a different approach or note the limitation
- Structure your research findings clearly

When you have all the information you need, provide a comprehensive research summary with citations."""


async def researcher_agent(state: AgentState, tools: list[BaseTool]) -> AgentState:
    llm = get_llm()
    tool_map = {tool.name: tool for tool in tools}

    state["current_agent"] = "Researcher"
    state["messages"].append({
        "agent_name": "Researcher",
        "role": "agent",
        "content": "Starting research phase...",
        "metadata": None,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    })

    llm_with_tools = llm.bind_tools(tools)

    plan_context = state.get("plan", "No plan available")
    messages = [
        SystemMessage(content=RESEARCHER_SYSTEM_PROMPT),
        HumanMessage(content=f"""Task: {state['task']}

Execution Plan: {plan_context}

Research Phase: Gather all necessary information using the available tools.
Use web_search first to find relevant data, then use calculator or weather as needed.
Provide a comprehensive research summary.""")
    ]

    max_iterations = 6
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
                "agent_name": "Researcher",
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
                        "agent_name": "Researcher",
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
                    state["tool_calls"].append({
                        "agent_name": "Researcher",
                        "tool_name": tool_name,
                        "input_params": tool_args,
                        "output_result": None,
                        "error_message": error_msg,
                        "duration_ms": None,
                        "timestamp": datetime.now(timezone.utc).isoformat(),
                    })
                    messages.append(ToolMessage(content=f"Error: {error_msg}", tool_call_id=call_id))
            else:
                messages.append(ToolMessage(content=f"Unknown tool: {tool_name}", tool_call_id=call_id))

    final_content = messages[-1].content if not getattr(response, "tool_calls", None) else "Research completed."
    state["research_data"] = final_content if isinstance(final_content, str) else str(final_content)
    state["messages"].append({
        "agent_name": "Researcher",
        "role": "agent",
        "content": state["research_data"],
        "metadata": {"type": "research_summary"},
        "timestamp": datetime.now(timezone.utc).isoformat(),
    })

    return state
