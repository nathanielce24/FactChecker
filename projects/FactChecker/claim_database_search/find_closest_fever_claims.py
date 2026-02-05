from claim_database_search.claim_similarity import (
    find_closest_claims,
    load_claim_database,
)

fever_embeddings, labels, claims = load_claim_database(
    "fever_embedding/fever_embeddings.npy",
    "fever_embedding/labels.npy",
    "fever_embedding/claims.npy",
)

def find_closest_fever_claims(query: str, top_k: int = 5):
    results = find_closest_claims(query, fever_embeddings, claims, labels, top_k=top_k)
    for result in results:
        result["dataset"] = "FEVER"
    return results