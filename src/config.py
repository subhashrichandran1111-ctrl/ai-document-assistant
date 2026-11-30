from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
VECTORSTORE_DIR = BASE_DIR / "vectorstore"
VECTORSTORE_FILE = VECTORSTORE_DIR / "documents.json"

OLLAMA_URL = "http://localhost:11434"
EMBEDDING_MODEL = "nomic-embed-text"
LLM_MODEL = "llama3.2:1b"

CHUNK_SIZE = 900
CHUNK_OVERLAP = 120
TOP_K = 6
BATCH_SIZE = 16
REQUEST_TIMEOUT = 300

# A low floor only removes clearly unrelated matches. Relevance is also
# improved by section-aware ranking and keyword overlap.
MIN_RELEVANCE_SCORE = 0.18

DATA_DIR.mkdir(parents=True, exist_ok=True)
VECTORSTORE_DIR.mkdir(parents=True, exist_ok=True)
