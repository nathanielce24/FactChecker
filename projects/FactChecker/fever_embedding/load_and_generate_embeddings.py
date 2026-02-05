from datasets import load_dataset
from sentence_transformers import SentenceTransformer
from huggingface_hub import snapshot_download
import numpy as np
import os
import json


model = SentenceTransformer("all-MiniLM-L6-v2")

input_path = "fever_embedding\\train.jsonl"
output_path = "fever_embeddings.npy"

claims = []
labels = []

with open(input_path, "r") as f:
    for line in f:
        item = json.loads(line)
        claims.append(item["claim"])
        labels.append(item["label"])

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