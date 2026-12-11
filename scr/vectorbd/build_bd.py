from langchain_community.document_loaders import UnstructuredPDFLoader
from langchain_core.documents import Document
from langchain_community.document_loaders import UnstructuredWordDocumentLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from scr.Settings.app_settings import get_settings

from pathlib import Path
import logging


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)

settings = get_settings()

def load_docx(path: str) -> list[Document]:
    loader = UnstructuredWordDocumentLoader(path)
    return loader.load()

def load_pdf(path: str) -> list[Document]:
    loader = UnstructuredPDFLoader(
    file_path= path, 
    mode='single', 
    strategy='auto',
    languages=["rus", "eng"]
    )
    return loader.load()


def load_folder(folder: str) -> list[Document]:
    folder_path = Path(folder)
    all_docs: list[Document] = []

    for file in folder_path.iterdir():
        if not file.is_file():
            continue

        suffix = file.suffix.lower()

        if suffix == ".pdf":
            all_docs.extend(load_pdf(str(file)))
        elif suffix in (".docx", ".doc"):
            all_docs.extend(load_docx(str(file)))
    return all_docs


def build_vector_store():    
    # 1. Загрузка всех документов из папки
    str_path = str(settings.RAW_DATA_PATH)
    docs = load_folder(str_path)

    # 2. Chunking
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1500,
        chunk_overlap=400,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = splitter.split_documents(docs)
    logger.info(f"Всего чанков: {len(chunks)}")

    # 3. Эмбеддинги
    embeddings = OpenAIEmbeddings(
        model=settings.EMBEDDINGS_MODEL,
        base_url=settings.EMBEDDINGS_URL,
        api_key=settings.EMBEDDINGS_API_KEY.get_secret_value()
        )
    
    # 4. Векторная БД
    persist_dir = str(settings.COLLECTION_PATH)
    collection_name = settings.COLLECTION_NAME
    collection_metadata = {"hnsw:space": "cosine"}

    # Проверяем, существует ли уже база
    db_exists = Path(persist_dir).exists() and any(Path(persist_dir).iterdir())

    if not db_exists:
        logger.info("База не найдена — создаём новую.")
        chunks = splitter.split_documents(docs)
        logger.info(f"Всего чанков: {len(chunks)}")
        vector_store = Chroma.from_documents(
            chunks,
            embedding=embeddings,
            persist_directory=persist_dir,
            collection_name=collection_name,
            collection_metadata=collection_metadata,
        )
        return vector_store

    # --- База уже есть: подключаемся и определяем новые файлы ---
    logger.info("База найдена — выполняем инкрементальное обновление.")
    vector_store = Chroma(
        persist_directory=persist_dir,
        collection_name=collection_name,
        embedding_function=embeddings,
        collection_metadata=collection_metadata,
    )

    # Получаем список источников, уже находящихся в базе
    existing = vector_store.get(include=["metadatas"])
    existing_sources = {
        Path(meta["source"]).resolve()
        for meta in existing["metadatas"]
        if meta and "source" in meta
    }
    logger.info(f"В базе уже {len(existing_sources)} файлов.")

    # Оставляем только документы из новых файлов
    new_docs = [
        doc for doc in docs
        if "source" in doc.metadata
        and Path(doc.metadata["source"]).resolve() not in existing_sources
    ]

    if not new_docs:
        logger.info("Новых файлов нет — база актуальна.")
        return vector_store

    # Определяем, какие именно файлы новые (для лога)
    new_files = {Path(d.metadata["source"]).name for d in new_docs}
    logger.info(f"Новых файлов: {len(new_files)} -> {sorted(new_files)}")

    chunks = splitter.split_documents(new_docs)
    logger.info(f"Новых чанков: {len(chunks)}")

    vector_store.add_documents(chunks)
    logger.info("Новые документы добавлены в базу.")
    return vector_store
