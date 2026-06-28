from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from typing import List
from app.config import settings

class DocumentSplitter:
    """Split documents into chunks with configurable strategies."""

    def __init__(self, chunk_size:int = 0, chunk_overlap:int = 0):
        self.chunk_size = chunk_size or settings.CHUNK_SIZE
        self.chunk_overlap = chunk_overlap or settings.CHUNK_OVERLAP

    def split(self, documents:List[Document]) -> List[Document]:
        """Split documents into chunks preserving metadata."""
        splitter = RecursiveCharacterTextSplitter(
            chunk_size = self.chunk_size,
            chunk_overlap = self.chunk_overlap,
            separators=["\n\n","\n",". ", " ",""],
            length_function = len
        )

        chunks = splitter.split_documents(documents)

        for i, chunk in enumerate(chunks):
            chunk.metadata["chunk_index"] = i
            chunk_id = (
                f"{chunk.metadata.get('source','unknown')}"
                f"p{chunk.metadata.get('page',0)}_"
                f"c{i}"
            )

            chunk.metadata["chunk_id"] = chunk_id
        
        print(f"[+] Split {len(documents)} documents into {len(chunks)} chunks.")
        print(f"[+] Chunk Size: {self.chunk_size}\tChunk Overlap: {self.chunk_overlap}.")
        return chunks