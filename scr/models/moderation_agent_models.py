from pydantic import BaseModel, Field
from scr.models.base_agent_models import BaseAgentOutput, BaseAgentInput


class ModerationAgentInput(BaseAgentInput):
    pass


class ModerationAgentOutput(BaseAgentOutput):
        """Результат модерации: относится ли запрос к области агрономии."""
        is_relevant: bool = Field(description="True, если запрос относится к агрономии, выращиванию растений или смежным темам; иначе False")
        reason: str = Field(description="Краткое и чёткое объяснение причины решения")