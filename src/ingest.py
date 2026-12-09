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

POLICY_DEPARTMENTS = {
    "HR_Policy.pdf": "HR",
    "Travel_Policy.pdf": "Finance",
    "Expense_Policy.pdf": "Finance",
    "IT_Support_Guide.pdf": "IT Support",
}


def ingest_policies() -> None:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=900,
        chunk_overlap=150,
    )

    all_chunks = []

    for filename, department in POLICY_DEPARTMENTS.items():
        filepath = os.path.join(POLICIES_DIR, filename)
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Missing policy file: {filepath}")

        loader = PyPDFLoader(filepath)
        pages = loader.load()
        chunks = splitter.split_documents(pages)

        for chunk in chunks:
            chunk.metadata["department"] = department
            chunk.metadata["source"] = filename
            chunk.metadata["page"] = chunk.metadata.get("page", 0) + 1

        all_chunks.extend(chunks)
        print(f"Loaded {filename} -> {len(chunks)} chunks tagged as '{department}'")

    if os.path.exists(CHROMA_PERSIST_DIR):
        shutil.rmtree(CHROMA_PERSIST_DIR)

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

    print(f"\nSuccessfully indexed {len(all_chunks)} total chunks into '{CHROMA_PERSIST_DIR}'.")


if __name__ == "__main__":
    ingest_policies()
