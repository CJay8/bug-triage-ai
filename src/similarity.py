"""Semantic similarity module for duplicate bug detection."""
import os
from typing import List, Dict, Tuple, Optional
import numpy as np


class SimilarityDetector:
    """Detects similar bugs using sentence embeddings."""
    
    def __init__(self, mock: bool | None = None):
        if mock is None:
            mock = os.environ.get("BUG_AI_MOCK", "0") == "1"
        self._mock = mock
        
        if self._mock:
            self._model = None
        else:
            try:
                from sentence_transformers import SentenceTransformer
                # Use a lightweight, fast model for production
                self._model = SentenceTransformer('all-MiniLM-L6-v2')
            except ImportError as e:
                raise ImportError(
                    "sentence-transformers not installed. Install with 'pip install sentence-transformers'."
                ) from e
    
    def _mock_similarity(self, text1: str, text2: str) -> float:
        """Simple mock similarity based on word overlap."""
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())
        if not words1 or not words2:
            return 0.0
        intersection = len(words1 & words2)
        union = len(words1 | words2)
        return intersection / union if union > 0 else 0.0
    
    def compute_similarity(self, text1: str, text2: str) -> float:
        """Compute cosine similarity between two texts."""
        if self._mock:
            return self._mock_similarity(text1, text2)
        
        embeddings = self._model.encode([text1, text2])
        cos_sim = np.dot(embeddings[0], embeddings[1]) / (
            np.linalg.norm(embeddings[0]) * np.linalg.norm(embeddings[1])
        )
        return float(cos_sim)
    
    def find_similar(
        self,
        query_text: str,
        corpus_texts: List[str],
        corpus_ids: Optional[List] = None,
        top_k: int = 5,
        threshold: float = 0.7
    ) -> List[Dict]:
        """
        Find similar bugs from a corpus.
        
        Args:
            query_text: The bug description to search for
            corpus_texts: List of bug descriptions to search in
            corpus_ids: Optional IDs corresponding to corpus_texts
            top_k: Maximum number of results to return
            threshold: Minimum similarity score (0-1)
            
        Returns:
            List of dicts with 'id', 'text', 'similarity' keys, sorted by similarity
        """
        if not corpus_texts:
            return []
        
        if corpus_ids is None:
            corpus_ids = list(range(len(corpus_texts)))
        
        similarities = []
        for idx, text in enumerate(corpus_texts):
            sim = self.compute_similarity(query_text, text)
            if sim >= threshold:
                similarities.append({
                    'id': corpus_ids[idx],
                    'text': text,
                    'similarity': sim
                })
        
        # Sort by similarity descending
        similarities.sort(key=lambda x: x['similarity'], reverse=True)
        return similarities[:top_k]
    
    def batch_similarities(self, texts: List[str]) -> np.ndarray:
        """
        Compute pairwise similarity matrix for a list of texts.
        
        Returns:
            NxN numpy array where element [i,j] is similarity between texts[i] and texts[j]
        """
        if self._mock:
            n = len(texts)
            matrix = np.zeros((n, n))
            for i in range(n):
                for j in range(n):
                    if i == j:
                        matrix[i, j] = 1.0
                    else:
                        matrix[i, j] = self._mock_similarity(texts[i], texts[j])
            return matrix
        
        embeddings = self._model.encode(texts)
        # Compute cosine similarity matrix
        norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
        normalized = embeddings / norms
        similarity_matrix = np.dot(normalized, normalized.T)
        return similarity_matrix
