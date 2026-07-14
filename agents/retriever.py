from vectorstore.chroma_store import ChromaStore
from vectorstore.embeddings import EmbeddingManager
from typing import List, Dict, Any

class Retriever:
    def __init__(self, vector_store: ChromaStore, embedding_manager: EmbeddingManager):
        self.vector_store = vector_store
        self.embedding_manager = embedding_manager

    def retrieve(self, query: str, top_k = 5, score_threshold: float = 0.0) -> List[Dict[str, Any]]:
        print(f"Retriving for the query: {query}")
        print(f"Top K: {top_k}, Score threshold: {score_threshold}")

        query_embedding = self.embedding_manager.generate_embeddings([query])[0]

        if self.vector_store.collection is None:
            raise RuntimeError("Vector store collection is not initialized.")


        try:
            results = self.vector_store.collection.query(
                query_embeddings=[query_embedding.tolist()],
                n_results=top_k
            )

            retrieved_docs = []

            documents = results.get("documents")
            if documents is None:
                raise RuntimeError("ChromaDB did not return Documents.")
            documents = documents[0]

            metadatas = results.get("metadatas")
            if metadatas is None:
                raise RuntimeError("ChromaDB did not return metadatas.")
            metadatas = metadatas[0]

            distances = results.get("distances")
            if distances is None:
                raise RuntimeError("ChromaDB did not return distances.")
            distances = distances[0]

            ids = results.get("ids")
            if ids is None:
                raise RuntimeError("ChromaDB did not return ids.")
            ids = ids[0]

            for i, (doc_id, document, metadata, distance) in enumerate(zip(ids, documents, metadatas, distances)):
                similarity_score = 1 - distance

                if similarity_score >= score_threshold:
                    retrieved_docs.append({
                        'ids':doc_id,
                        'content':document,
                        'metadata':metadata,
                        'similarity_score': similarity_score,
                        'distance':distance,
                        'rank': i+1
                    })
            print(f"Retrived {len(retrieved_docs)} docments (after filtering)")
            
            return retrieved_docs
        
        except Exception as e:
            print(f"Error during retrieval: {e}")
            return []
        
rag_retriever=Retriever(ChromaStore(),EmbeddingManager())