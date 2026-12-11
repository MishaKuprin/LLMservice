from scr.agents.base_agent_class import BaseAgent
from langchain_core.messages import SystemMessage, HumanMessage
from scr.agents.agent_state import AgentState
from scr.models.assistant_agent_models import AssistantAgentOutput
import logging

logger = logging.getLogger(__name__)

class AssistantAgent(BaseAgent):

    def __init__(self):
        super().__init__(name="assistant_agent",structured_output_model=AssistantAgentOutput)

    def answer_query(self, state: AgentState) -> dict:

        logger.info("[%s] Выполнение агента запушено", self.name)
        logger.debug("[%s] Входное состояние: %s...", self.name, state.get('messages', 'N/A')[:100])

        messages = [
            SystemMessage(content=self.get_system_prompt()),
            *state.get("messages", []),
            HumanMessage(content=state["user_query"]),
        ]

        state["assistant_output"] = self.get_llm_model_tools().with_structured_output(AssistantAgentOutput).invoke(messages)
        state["messages"] =  self.get_llm_model_tools().invoke(messages)

        logger.info("[%s] Выполнение агента закончено с успехом", self.name)

        return state