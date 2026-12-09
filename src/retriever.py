from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma

from src.config import (
    OLLAMA_BASE_URL,
    EMBED_MODEL,
    CHROMA_PERSIST_DIR,
    COLLECTION_NAME,
)


def get_department_retriever(department: str, k: int = 4):
    embeddings = OllamaEmbeddings(
        base_url=OLLAMA_BASE_URL,
        model=EMBED_MODEL,
    )

    vectorstore = Chroma(
        persist_directory=CHROMA_PERSIST_DIR,
        embedding_function=embeddings,
        collection_name=COLLECTION_NAME,
    )

    return vectorstore.as_retriever(
        search_kwargs={
            "filter": {"department": department},
            "k": k,
        }
    )
