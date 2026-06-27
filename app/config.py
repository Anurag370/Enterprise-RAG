import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    GROQ_API_KEY:str = os.getenv("GROQ_API_KEY","")
    LLM_MODEL:str = os.getenv("LLM_MODEL","llama-3.3-70b-versatile")
    EMBEDDING_MODEL:str = os.getenv("EMBEDDING_MODEL","")
    CHUNK_SIZE: int = int(os.getenv("CHUNK_SIZE", "1000"))
    CHUNK_OVERLAP: int = int(os.getenv("CHUNK_OVERLAP", "200"))
    CHROMA_PERSIST_DIR: str = os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")
    RETRIEVAL_TOP_K: int = int(os.getenv("RETRIEVAL_TOP_K", "5"))
    RERANK_TOP_K: int = int(os.getenv("RERANK_TOP_K", "3"))


settings = Settings()