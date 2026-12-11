from scr.agents.base_agent_class import BaseAgent
from langchain_core.messages import SystemMessage, HumanMessage
from scr.agents.agent_state import AgentState
from scr.models.moderation_agent_models import ModerationAgentOutput
import logging

logger = logging.getLogger(__name__)

class ModerationAgent(BaseAgent):

    def __init__(self):
        super().__init__(name="moderation_agent",structured_output_model=ModerationAgentOutput)

    def moderate_query(self, state: AgentState) -> dict:

        logger.info("[%s] Выполнение агента запушено", self.name)
        logger.debug("[%s] Входное состояние: %s...", self.name, state.get('messages', 'N/A')[:100])

        messages = [
            SystemMessage(content=self.get_system_prompt()),
            HumanMessage(content=state["user_query"]),
        ]
        state["moderation_output"] = self.get_llm_model().with_structured_output(ModerationAgentOutput).invoke(messages)

        logger.info("[%s] Выполнение агента закончено с успехом", self.name)
        
        return state
