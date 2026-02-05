from claim_database_search.claim_similarity import (
    find_closest_claims,
    load_claim_database,
)
from claim_database_search.find_closest_liar_claims import find_closest_liar_claims
from claim_database_search.find_closest_fever_claims import find_closest_fever_claims
from claim_database_search.find_closest_scifact_claims import find_closest_scifact_claims

SIMILARITY_THRESHOLD = 0.85

def get_similar_claims_string(query: str, top_k: int = 5) -> str:
    similar_claims = find_similar_claims(query, top_k=top_k)
    if not similar_claims:
        return None
    result_lines = []
    for claim_info in similar_claims:
        line = f"Claim: {claim_info['claim']}\nLabel: {claim_info['label']}\nDataset: {claim_info['dataset']}\nSimilarity: {claim_info['similarity']:.4f}\n"
        result_lines.append(line)
    return "\n".join(result_lines)

def find_similar_claims(query: str, top_k: int = 5):
    liar_claims = find_closest_liar_claims(query, top_k=top_k)
    fever_claims = find_closest_fever_claims(query, top_k=top_k)
    scifact_claims = find_closest_scifact_claims(query, top_k=top_k)

    claims = []
    
    claims = add_claims_to_list(claims, liar_claims)
    claims = add_claims_to_list(claims, fever_claims)
    claims = add_claims_to_list(claims, scifact_claims)

    return claims

def add_claims_to_list(claims_list, new_claims):
    for claim in new_claims:
        claims_list.append({
            "claim": claim["claim"],
            "label": claim["label"],
            "similarity": claim["similarity"],
            "dataset": claim["dataset"],
        })
    return [x for x in sorted(claims_list, key=lambda x: x["similarity"], reverse=True) if x["similarity"] > SIMILARITY_THRESHOLD]


