from claim_database_search.claim_similarity import (
    find_closest_claims,
    load_claim_database,
)


liar_embeddings, labels, claims = load_claim_database(
    "liar_embedding/liar_embeddings.npy",
    "liar_embedding/labels.npy",
    "liar_embedding/claims.npy",
)

def find_closest_liar_claims(query: str, top_k: int = 5):
    results = find_closest_claims(query, liar_embeddings, claims, labels, top_k=top_k)
    for result in results:
        result["dataset"] = "LIAR"
    return results

