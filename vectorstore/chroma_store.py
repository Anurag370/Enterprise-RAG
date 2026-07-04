import os
import chromadb
from vectorstore.embeddings import embedding_manager

class ChromaStore:
    """Manage embeddings in a ChromaDB vector store"""
    def __init__(self, collection_name:str = "documents", persist_directory:str = "data/vector_store"):
        """Initialize vector store"""

        self.collection_name = collection_name
        self.persist_directory = persist_directory
        self.client = None
        self.collection = None
        self.initialize_store()

    def initialize_store(self):
        """Initialize ChromaDB client"""

        try:
            os.makedirs(self.persist_directory, exist_ok=True)
            self.client = chromadb.PersistentClient(path = self.persist_directory)

            self.collection = self.client.get_or_create_collection(
                name= self.collection_name,
                metadata={
                    'description':'Emmbedings of documents.'
                }
            )
            print(f"Vector Store initialized. Collection: {self.collection_name}")
            print(f"No. of documents present in the collection: {self.collection.count()}")
        except Exception as e:
            print(f"Error while initializing vector store: {e}")

    def add_documents(self, chunks):
        self.chunks = chunks

        texts = [doc.page_content for doc in self.chunks]
        emmbedings = embedding_manager.generate_embeddings(texts)

        if len(self.chunks) != len(emmbedings):
            raise ValueError("Number of documents should match no. of emmbedings")
        
        ids = []
        metadatas = []
        documents_texts = []
        embeddings_list = []

        for (doc, emmbeding) in zip(self.chunks, emmbedings):
            metadata = dict(doc.metadata)

            id = metadata["chunk_id"]
            ids.append(id)

            metadatas.append(metadata)

            documents_texts.append(doc.page_content)

            embeddings_list.append(emmbeding.tolist())

        try:
            if self.collection is not None:
                self.collection.add(
                    ids=ids,
                    documents=documents_texts,
                    embeddings=embeddings_list,
                    metadatas=metadatas,
                )

                print(f"Sucessfully added {len(self.chunks)} documents to vector store.")
                print(f"Total documents is collection: {self.collection.count()}")

        except Exception as e:
            print(f"Error loading documents into the vector store: {e}")
            raise
            
