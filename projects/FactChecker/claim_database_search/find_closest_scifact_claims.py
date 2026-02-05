from claim_database_search.claim_similarity import (
    find_closest_claims,
    load_claim_database,
)

scifact_embeddings, labels, claims = load_claim_database(
    "scifact_embedding/scifact_embeddings.npy",
    "scifact_embedding/labels.npy",
    "scifact_embedding/claims.npy",
)

def find_closest_scifact_claims(query: str, top_k: int = 5):
    results = find_closest_claims(query, scifact_embeddings, claims, labels, top_k=top_k)
    for result in results:
        result["dataset"] = "SciFact"
    return results

