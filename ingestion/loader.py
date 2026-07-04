from langchain_core.documents import Document
from langchain_community.document_loaders import PyPDFLoader, TextLoader, Docx2txtLoader
from typing import List
import os

class DocumentLoader:
    """To load documents from multiple file formats"""

    SUPPORTED_EXTENSIONS = {".pdf",".txt", ".docx"}

    def __init__(self, data_dir:str = "data/documents"):
        self.data_dir = data_dir

    def load_file(self, file_path:str) -> List[Document]:
        """Load a single file and return document objects"""
        ext = os.path.splitext(file_path)[1].lower()

        if ext not in self.SUPPORTED_EXTENSIONS:
            raise ValueError(f"[-] Unsupported file type: {ext}.")

        if ext == ".pdf":
            loader = PyPDFLoader(file_path)
        elif ext == ".txt":
            loader = TextLoader(file_path, encoding="utf-8")
        elif ext == ".docx":
            loader = Docx2txtLoader(file_path)
        else:
            raise ValueError(f"Unsupported file type: {ext}")

        documents = loader.load()

        for doc in documents:
            doc.metadata["file_path"] = file_path
            doc.metadata["file_type"] = ext

        return documents
    
    def load_directory(self) -> List[Document]:
        """Load all supported files from the data directory"""
        print("[*] Started loading....")

        all_documents = []

        for filename in os.listdir(self.data_dir):
            file_path = os.path.join(self.data_dir, filename)
            if not os.path.isfile(file_path):
                continue

            ext = os.path.splitext(file_path)[1].lower()
            if ext not in self.SUPPORTED_EXTENSIONS:
                continue

            try:
                docs = self.load_file(file_path)
                all_documents.extend(docs)
                print(f"[+] Loaded {len(docs)} pages from {filename}.")
            except Exception as e:
                print(f"[-] Error loading {filename}.")

        print(f"[+] Total: {len(all_documents)} documents pages loded.")
        return all_documents
