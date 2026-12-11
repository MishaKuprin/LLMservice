from langgraph.graph import StateGraph, START, END
from scr.agents.moderation_agent_class import ModerationAgent
from scr.agents.agent_state import AgentState
from scr.agents.assistant_agent_class import AssistantAgent
from langgraph.prebuilt import ToolNode, tools_condition
from scr.tools.search_tool import VectorSearchTool
from langgraph.graph.state import CompiledStateGraph

def route_after_moderation(state: AgentState) -> str:
    """Маршрутизация после модерации: в assistant или END."""
    if state["moderation_output"].is_relevant:
        return "assistant"
    return END


def build_graph() -> CompiledStateGraph:

    mod = ModerationAgent()
    assist = AssistantAgent()
    vector_search = VectorSearchTool()

    graph = StateGraph(AgentState)
    graph.add_node("moderate", mod.moderate_query)
    graph.add_node("assistant", assist.answer_query)
    graph.add_node("tools", ToolNode([vector_search]))

    graph.add_edge(START, "moderate")
    graph.add_conditional_edges("moderate",route_after_moderation,{"assistant": "assistant", END: END},)
    graph.add_conditional_edges("assistant", tools_condition,{"tools": "tools", END: END},)
    graph.add_edge("tools", "assistant")

    compiled_graph = graph.compile()

    return compiled_graph