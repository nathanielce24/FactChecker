from __future__ import annotations

from typing import List, Dict, Optional

import numpy as np
from sentence_transformers import SentenceTransformer


MODEL_NAME = "all-MiniLM-L6-v2"
_model: Optional[SentenceTransformer] = None


def get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer(MODEL_NAME)
    return _model


def load_claim_database(
    embeddings_path: str,
    labels_path: str,
    claims_path: str,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    embeddings = np.load(embeddings_path)
    labels = np.load(labels_path)
    claims = np.load(claims_path, allow_pickle=True)
    return embeddings, labels, claims


def get_embedding(text: str, model: Optional[SentenceTransformer] = None) -> np.ndarray:
    return (model or get_model()).encode(
        text,
        convert_to_numpy=True,
        normalize_embeddings=True,
    )


def find_closest_claims(
    query: str,
    embeddings: np.ndarray,
    claims: np.ndarray,
    labels: np.ndarray,
    top_k: int = 3,
    model: Optional[SentenceTransformer] = None,
) -> List[Dict[str, object]]:
    query_embedding = get_embedding(query, model=model)
    similarities = np.dot(embeddings, query_embedding)
    top_k_indices = np.argsort(similarities)[-top_k:][::-1]

    closest_claims: List[Dict[str, object]] = []
    for idx in top_k_indices:
        closest_claims.append(
            {
                "claim": claims[idx],
                "label": labels[idx],
                "similarity": similarities[idx],
            }
        )

    return closest_claims
