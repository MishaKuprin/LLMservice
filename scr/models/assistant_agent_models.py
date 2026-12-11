from pydantic import Field
from scr.models.base_agent_models import BaseAgentOutput, BaseAgentInput


class AssistantAgentInput(BaseAgentInput):
    pass


class AssistantAgentOutput(BaseAgentOutput):
        
        answer: str = Field(description="Ответ на запрос пользователя с использованием результатов поиска информации в базе данных")