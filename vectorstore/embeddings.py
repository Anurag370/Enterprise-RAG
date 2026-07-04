import numpy as np
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Tuple, Any
from sklearn.metrics.pairwise import cosine_similarity
from app.config import settings

class EmbeddingManager:

    def __init__(self, model_name:str = "all-MiniLM-L6-v2"):
        """Initialize Embedding Manager"""

        self.model_name = model_name
        self.model = None
        self.load_model()

    def load_model(self):
        """Load the Embedding Model"""
        try:
            print(f"Loading Embedding model: {self.model_name}")
            self.model = SentenceTransformer(self.model_name)
            print(f"Model successfully loaded with dimensions of: {self.model.get_embedding_dimension()}")

        except Exception as e:
            print(f"[-] Error loading the model {self.model_name}: {e}")
            raise

    def generate_embeddings(self, text: List[str]) -> np.ndarray:
        """Genrate Embeddings for a list of text"""

        if not self.model:
            raise ValueError("[*] Model not loaded.")
        
        print("="*50)
        print(f"[+] Generating Embeddings for {len(text)} texts...")
        embeddings = self.model.encode(text, show_progress_bar=True, convert_to_numpy=True)
        print(f"Genrated embeddings with shape: {embeddings.shape}")
        print("="*50)

        return embeddings
    
embedding_manager = EmbeddingManager()