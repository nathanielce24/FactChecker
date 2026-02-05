import numpy as np

input_path = "liar_embedding\\train.tsv"
claims_output_path = "claims.npy"

claims = []

# LIAR dataset format: ID, label, claim, topics, speaker, title, state, party, barely_true, false, half_true, mostly_true, true, context
with open(input_path, "r", encoding="utf-8") as f:
    for line in f:
        parts = line.strip().split("\t")
        if len(parts) >= 3:
            claim = parts[2]  # Claim is third column
            claims.append(claim)

np.save(claims_output_path, np.array(claims, dtype=object))

print(f"Saved {len(claims)} claims to {claims_output_path}")
