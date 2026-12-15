import os
import shutil
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma
from src.config import (
    OLLAMA_BASE_URL,
    EMBED_MODEL,
    CHROMA_PERSIST_DIR,
    COLLECTION_NAME,
    POLICIES_DIR,
)

POLICY_DEPARTMENT_MAP = {
    "HCloud Innovation - HR Policy.pdf": "HR",
    "HCloud Innovation - Travel Policy.pdf": "Finance",
    "HCloud Innovation - Expense Policy.pdf": "Finance",
    "HCloud Innovation - IT Support Guide.pdf": "IT Support",
}


def ingest_policies() -> None:
    if os.path.exists(CHROMA_PERSIST_DIR):
        shutil.rmtree(CHROMA_PERSIST_DIR)

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=900,
        chunk_overlap=150,
    )

    all_chunks = []
    for filename, department in POLICY_DEPARTMENT_MAP.items():
        file_path = os.path.join(POLICIES_DIR, filename)
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Missing policy file: {file_path}")

        loader = PyPDFLoader(file_path)
        pages = loader.load()
        chunks = splitter.split_documents(pages)

        for chunk in chunks:
            chunk.metadata["department"] = department
            chunk.metadata["source"] = filename
            chunk.metadata["page"] = chunk.metadata.get("page", 0) + 1

        all_chunks.extend(chunks)
        print(f"Indexed {len(chunks)} chunks from {filename} -> department='{department}'")

    embeddings = OllamaEmbeddings(
        base_url=OLLAMA_BASE_URL,
        model=EMBED_MODEL,
    )

    Chroma.from_documents(
        documents=all_chunks,
        embedding=embeddings,
        persist_directory=CHROMA_PERSIST_DIR,
        collection_name=COLLECTION_NAME,
    )
    print(f"\nSuccessfully stored {len(all_chunks)} total chunks in '{COLLECTION_NAME}' at {CHROMA_PERSIST_DIR}")


if __name__ == "__main__":
    ingest_policies()
