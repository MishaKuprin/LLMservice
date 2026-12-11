from langchain_core.language_models import BaseChatModel
from typing import Optional, Type
from langchain_openai import ChatOpenAI
import os
from pathlib import Path
from pydantic import BaseModel
from scr.tools.search_tool import VectorSearchTool
from scr.Settings.app_settings import get_settings
import logging


logger = logging.getLogger(__name__)

class BaseAgent():

    def __init__(self, name: str, structured_output_model: Optional[Type[BaseModel]] = None, llm: Optional[BaseChatModel] = None, system_promt: Optional[str] = None,):
        self.name = name

    def get_system_prompt(self) -> str:
        """Загружает промт из файла"""
        settings = get_settings()

        try:
            prompt_path = Path(settings.PROMPTS_PATH)/f"{self.name}_promt.txt"
            return prompt_path.read_text(encoding="utf-8")
        
        except Exception as e:
            logger.error(f"Ошибка в получении системного промта для {self.name}: {e}")
            raise ValueError(f"Ошибка в получении системного промта для {self.name}: {e}")
    
    def get_llm_model(self):
        settings = get_settings()

        try:
            chat = ChatOpenAI(model=settings.MODERATION_AGENT_LLM_MODEL,
                   base_url=settings.MODERATION_AGENT_MODEL_URL,
                   api_key=settings.MODERATION_AGENT_API_KEY.get_secret_value()
                   )
            return chat
        
        except Exception as e:
            logger.error(f"Ошибка в получении модели для {self.name}: {e}")
            raise ValueError(f"Ошибка в получении модели для {self.name}: {e}")

    
    def get_llm_model_tools(self):
        settings = get_settings()
        vector_search = VectorSearchTool()

        try:

            llm =  ChatOpenAI(model=settings.ASSISTANT_AGENT_LLM_MODEL,
                          base_url=settings.ASSISTANT_AGENT_MODEL_URL,
                          api_key=settings.ASSISTANT_AGENT_API_KEY.get_secret_value()
                          )
            llm_with_tools = llm.bind_tools([vector_search])
            return llm_with_tools
        
        except Exception as e:
            logger.error(f"Ошибка в получении модели c инструментами для {self.name}: {e}")
            raise ValueError(f"Ошибка в получении модели c инструментами для {self.name}: {e}")   
        