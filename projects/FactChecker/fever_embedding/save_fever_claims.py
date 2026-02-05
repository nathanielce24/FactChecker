import json
import numpy as np

input_path = "fever_embedding\\train.jsonl"
claims_output_path = "claims.npy"

claims = []

with open(input_path, "r", encoding="utf-8") as f:
    for line in f:
        item = json.loads(line)
        claims.append(item["claim"])

np.save(claims_output_path, np.array(claims, dtype=object))

print(f"Saved {len(claims)} claims to {claims_output_path}")
