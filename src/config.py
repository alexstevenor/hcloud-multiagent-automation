import os
from dotenv import load_dotenv

load_dotenv()

EC2_PUBLIC_IP = os.getenv("EC2_PUBLIC_IP", "107.23.203.200")
OLLAMA_BASE_URL = f"http://{EC2_PUBLIC_IP}:11434"

GEN_MODEL = "llama3.2:1b"
EMBED_MODEL = "nomic-embed-text"

CHROMA_PERSIST_DIR = "./chroma_db"
COLLECTION_NAME = "hcloud_company_policies"
POLICIES_DIR = "./policies"
