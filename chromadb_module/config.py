import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent

DOCS_DIR = Path(os.getenv("RETENTION_DOCS_DIR", BASE_DIR / "retention_docs"))
CHROMA_PATH = os.getenv("CHROMA_PATH", str(BASE_DIR / "chroma_store"))
COLLECTION_NAME = os.getenv("CHROMA_COLLECTION", "retention_knowledge")

# "sentence-transformers" (default, real semantic embeddings)
# "hash" (offline test only: deterministic but NOT semantic)
EMBEDDING_BACKEND = os.getenv("EMBEDDING_BACKEND", "sentence-transformers")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")

CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "600"))       # max characters per chunk
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "100"))  # characters shared between chunks
