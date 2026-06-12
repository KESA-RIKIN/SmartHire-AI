import os
import ssl

# Bypass SSL certificate verification for environments with strict firewall/cert restrictions
try:
    ssl._create_default_https_context = ssl._create_unverified_context
    os.environ["CURL_CA_BUNDLE"] = ""
    os.environ["PYTHONHTTPSVERIFY"] = "0"
    
    # Try the newer httpx-based factory first
    try:
        from huggingface_hub import set_client_factory
        import httpx
        
        def my_client_factory() -> httpx.Client:
            return httpx.Client(verify=False)
            
        set_client_factory(my_client_factory)
    except ImportError:
        # Fall back to older requests-based factory
        try:
            from huggingface_hub import configure_http_backend
            import requests
            
            def backend_factory() -> requests.Session:
                session = requests.Session()
                session.verify = False  # Disable SSL verification
                return session

            configure_http_backend(backend_factory=backend_factory)
        except ImportError:
            pass
except Exception:
    pass

import numpy as np
from sentence_transformers import SentenceTransformer
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class SimilarityEngine:
    """
    Handles Sentence Transformer operations including embedding generation and 
    Cosine Similarity computation. It is designed as a reusable service with caching.
    """
    _model_instance = None

    @classmethod
    def get_model(cls, model_name: str = "all-MiniLM-L6-v2") -> SentenceTransformer:
        """
        Class method to lazily load and cache the Sentence Transformer model 
        to conserve memory and startup overhead.
        """
        if cls._model_instance is None:
            logger.info(f"Loading SentenceTransformer model: {model_name}...")
            # Load the model (sentence-transformers handles local download and caching automatically)
            cls._model_instance = SentenceTransformer(model_name)
            logger.info("Model loaded successfully.")
        return cls._model_instance

    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model_name = model_name
        # Trigger lazy load
        self.get_model(self.model_name)

    def get_embedding(self, text: str) -> np.ndarray:
        """
        Generates a dense vector embedding for the given text.
        """
        if not text.strip():
            # Return zero vector if text is empty
            model = self.get_model(self.model_name)
            dimension = model.get_sentence_embedding_dimension()
            return np.zeros(dimension)
            
        model = self.get_model(self.model_name)
        # encode returns a numpy array
        embedding = model.encode(text, convert_to_numpy=True)
        return embedding

    def calculate_similarity(self, text1: str, text2: str) -> float:
        """
        Calculates the Cosine Similarity between two texts.
        
        Formula: (A . B) / (||A|| * ||B||)
        Returns a float score between 0.0 and 1.0 (clamped).
        """
        if not text1.strip() or not text2.strip():
            return 0.0
            
        emb1 = self.get_embedding(text1)
        emb2 = self.get_embedding(text2)
        
        # Calculate dot product
        dot_product = np.dot(emb1, emb2)
        
        # Calculate magnitudes
        norm_emb1 = np.linalg.norm(emb1)
        norm_emb2 = np.linalg.norm(emb2)
        
        if norm_emb1 == 0 or norm_emb2 == 0:
            return 0.0
            
        cosine_sim = dot_product / (norm_emb1 * norm_emb2)
        
        # Clamp between 0.0 and 1.0
        return float(np.clip(cosine_sim, 0.0, 1.0))
