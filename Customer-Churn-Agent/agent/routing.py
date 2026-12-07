
from langchain_core.messages import AIMessage

from agent.state import AgentState


def route_after_agent(state: AgentState) -> str:

    if state["final_answer"]:
        return "end"

    last_message = state["messages"][-1]

    if not isinstance(last_message, AIMessage):
        return "end"

    if last_message.tool_calls:
        return "tools"

    return "end"


def route_after_tools(state: AgentState) -> str:

    if state["iteration_count"] >= 5:
        return "final"

    return "agent"
