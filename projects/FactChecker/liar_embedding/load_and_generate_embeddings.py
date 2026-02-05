from sentence_transformers import SentenceTransformer
import numpy as np
import os


model = SentenceTransformer("all-MiniLM-L6-v2")

input_path = "liar_embedding\\train.tsv"
output_path = "liar_embeddings.npy"

claims = []
labels = []

# LIAR dataset format: ID, label, claim, topics, speaker, title, state, party, barely_true, false, half_true, mostly_true, true, context
with open(input_path, "r", encoding="utf-8") as f:
    for line in f:
        parts = line.strip().split("\t")
        if len(parts) >= 3:
            label = parts[1]  # Label is second column
            claim = parts[2]  # Claim is third column
            claims.append(claim)
            labels.append(label)

embeddings = model.encode(
    claims, 
    batch_size=64,
    show_progress_bar=True,
    convert_to_numpy=True,
    normalize_embeddings=True
)

np.save(output_path, embeddings)
np.save("labels.npy", np.array(labels))

print(f"Embeddings shape: {embeddings.shape}")
print(f"Total claims processed: {len(claims)}")
