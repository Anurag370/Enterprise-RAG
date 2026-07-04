from typing import List
from langchain_core.documents import Document
from ingestion.loader import DocumentLoader
from ingestion.splitter import DocumentSplitter
from vectorstore.chroma_store import ChromaStore
from app.config import settings

class IngestionPipeline:
    """Complete Ingestion Pipeline from: Load -> Split -> Embed _> Store"""

    def __init__(self, data_dir:str = "data/documents"):
        self.loader = DocumentLoader(data_dir=data_dir)
        self.splitter = DocumentSplitter()
        self.vectorstore = ChromaStore()

    def run(self, file_path:str = "") -> dict:
        """Run the full igestion pipeline."""
        print("[*] Staring Ingestion Pipeline")
        print("="*50)
        print("[*] (Step: 1/3) Loading Documents...")
        if file_path:
            documents = self.loader.load_file(file_path)
        else:
            documents = self.loader.load_directory()

        if not documents:
            print("[*] No documents found. Aborting the Pipeline!")
            return {
                "status":"error",
                "message":"No Documents Found."
            }
        
        print("[*] (Step: 2/3) Splitting Documents into Chunks...")
        chunks = self.splitter.split(documents)

        if not chunks:
            print("[*] No chunks found. Aborting the Pipeline!")
            return {
                "status":"error",
                "message":"No chunks Found."
            }

        print("[*] (Step: 3/3) Embedding and Storing in Vector Database...")
        self.vectorstore.add_documents(chunks)

        stats = {
            "status": "success",
            "documents_loaded": len(documents),
            "chunk_created": len(chunks),
            "chunk_size": self.splitter.chunk_size,
            "chunk_overlap": self.splitter.chunk_overlap 
        }
        print("="*50)
        print("Ingestion Complete!")
        print(f"Documents: {stats['documents_loaded']}.")
        print(f"Chunks: {stats['chunk_created']}.")
        print("="*50)

        return stats
