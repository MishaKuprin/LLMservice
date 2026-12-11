from langchain.tools import BaseTool
from pydantic import BaseModel, Field
from chromadb import HttpClient
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
import logging
from scr.Settings.app_settings import get_settings

logger = logging.getLogger(__name__)

class VectorSearchInput(BaseModel):
    """Input schema for vector search tool."""
    query: str = Field(
        min_length=1,
        description="The query to search for similarity"
    )

class VectorSearchTool(BaseTool):

    name: str = "vector_search"
    description: str = (
        "Ищут похожую информацию о растениях, используя векторные вложения и косинусное сходство. "
        "Используй этот инструмент для поиска информации о растениях, которые семантически похожи на заданный вектор запроса. "
        "Результаты основаны исключительно на семантическом сходстве с запросом пользователя. "
    )
    args_schema: type[BaseModel] = VectorSearchInput


    def _run(self, query: str, **kwargs) -> str:
        settings = get_settings()
        #PERSIST_DIR = settings.COLLECTION_PATH
        COLLECTION_NAME = settings.COLLECTION_NAME
        embeddings = OpenAIEmbeddings(model=settings.EMBEDDINGS_MODEL,base_url=settings.EMBEDDINGS_URL,
                                      api_key=settings.EMBEDDINGS_API_KEY.get_secret_value(),)

        chroma_client = HttpClient(host=settings.DATABASE_HOST, port=settings.DATABASE_PORT)

        vector_store = Chroma(client=chroma_client,collection_name=settings.COLLECTION_NAME,embedding_function=embeddings,)
        
        results = vector_store.similarity_search_with_relevance_scores(query, k=2)

        return "\n\n".join([doc.page_content for doc, score in results])