from typing import Optional
from pydantic import Field, field_validator, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache
from pathlib import Path

BASE_DIR    = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR.parent.parent  

class AppSettings(BaseSettings):
    
    model_config = SettingsConfigDict(
        env_file=PROJECT_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )
    # Application metadata
    APP_NAME: str = Field(
        default="Сельхоз ассистент",
        description="Имя приложения"
    )
    
    VERSION: str = Field(
        default="0.1.0",
        description="Версия приложения"
    )

    LOG_LEVEL: str = Field(
        default="INFO",
        description="Уровень логов"
    )

    # Embeddings settings
    EMBEDDINGS_URL: str = Field(
        default="https://openrouter.ai/api/v1",
        description="URL к платформе с моделями"
    )

    EMBEDDINGS_MODEL: str = Field(
        default="text-embedding-3-large",
        description="Имя модели для эмбеддингов"
    )
    EMBEDDINGS_API_KEY: SecretStr = Field(...)

    # LLM settings
    MODERATION_AGENT_LLM_MODEL: str = Field(
        default="gpt-4o-mini-2024-07-18", # для ollama "qwen3:8b",  ,
        description="Модель для агентов"
    )

    MODERATION_AGENT_MODEL_URL: str = Field(
        default="https://openrouter.ai/api/v1", # для ollama "http://localhost:11434/v1"
        description="URL к платформе с моделями"
    )

    MODERATION_AGENT_API_KEY: SecretStr = Field(...)

    ASSISTANT_AGENT_LLM_MODEL: str = Field(
        default="gpt-4o-mini-2024-07-18",
        description="Модель для агентов"
    )

    ASSISTANT_AGENT_MODEL_URL: str = Field(
        default="https://openrouter.ai/api/v1",
        description="URL к платформе с моделями"
    )

    ASSISTANT_AGENT_API_KEY: SecretStr = Field(...)

    # DataBase settings
    COLLECTION_NAME: Optional[str] = Field(
        default="test_col",
        description="Название базы данных"
    )
    
    DATABASE_HOST: Optional[str] = Field(
        default="localhost",
        description="Хост базы данных"
    )

    DATABASE_PORT: int = Field(
        default=8000,
        ge=1,
        le=65535,
        description="Порт базы данных"
    )

    RAW_DATA_PATH: Path = Field(
        default=PROJECT_DIR / "scr" / "vectorbd" / "raw_data",
        description="Путь к необработанным данным"
    )

    @field_validator("RAW_DATA_PATH", mode="after")
    @classmethod
    def _abs_collection(cls, v: Path) -> Path:
        return v if v.is_absolute() else (PROJECT_DIR / v).resolve()
    
    COLLECTION_PATH: Path = Field(
        default=PROJECT_DIR / "scr" / "vectorbd" / "data_collection",
        description="Путь к базе данных"
    )

    @field_validator("COLLECTION_PATH", mode="after")
    @classmethod
    def _abs_collection(cls, v: Path) -> Path:
        return v if v.is_absolute() else (PROJECT_DIR / v).resolve()
    
    PROMPTS_PATH: Path = Field(
        default= PROJECT_DIR / "scr" / "prompts",
        description="Path to prompts"
    )
    @field_validator("PROMPTS_PATH", mode="after")
    @classmethod
    def _abs(cls, v: Path) -> Path:
        return v if v.is_absolute() else (PROJECT_DIR / v).resolve()

@lru_cache(maxsize=1)
def get_settings() -> AppSettings:
    return AppSettings()

# Export a cached settings instance for convenient imports across the codebase
settings: AppSettings = get_settings()