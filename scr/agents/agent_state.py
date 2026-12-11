from typing import TypedDict, NotRequired, Annotated, List
from scr.models.moderation_agent_models import ModerationAgentOutput
from scr.models.assistant_agent_models import AssistantAgentOutput
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage

class AgentState(TypedDict):
    user_query: str
    moderation_output: NotRequired[ModerationAgentOutput]
    assistant_output: NotRequired[AssistantAgentOutput]
    messages: NotRequired[Annotated[List[BaseMessage], add_messages]]