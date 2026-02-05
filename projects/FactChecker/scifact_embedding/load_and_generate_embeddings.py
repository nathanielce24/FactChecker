import json
import os
import tarfile
from collections import Counter

import numpy as np
from sentence_transformers import SentenceTransformer


MODEL_NAME = "all-MiniLM-L6-v2"
DATA_ARCHIVE = "scifact_embedding\\data.tar.gz"
DATA_DIR = "scifact_embedding\\data"
INPUT_PATH = os.path.join(DATA_DIR, "claims_train.jsonl")
OUTPUT_PATH = "scifact_embedding\\scifact_embeddings.npy"


def ensure_data_extracted() -> None:
    if os.path.exists(INPUT_PATH):
        return
    if not os.path.exists(DATA_ARCHIVE):
        raise FileNotFoundError(f"Missing dataset archive: {DATA_ARCHIVE}")

    os.makedirs(DATA_DIR, exist_ok=True)
    with tarfile.open(DATA_ARCHIVE, "r:gz") as tar:
        tar.extractall(path="scifact_embedding")


model = SentenceTransformer(MODEL_NAME)

ensure_data_extracted()

claims = []
labels = []

with open(INPUT_PATH, "r", encoding="utf-8") as f:
    for line in f:
        item = json.loads(line)
        claim = item.get("claim")
        if claim is None:
            continue

        evidence = item.get("evidence", {})
        evidence_labels = []
        for doc_evidence in evidence.values():
            for ev in doc_evidence:
                ev_label = ev.get("label")
                if ev_label:
                    evidence_labels.append(ev_label)

        if evidence_labels:
            label = Counter(evidence_labels).most_common(1)[0][0]
        else:
            label = "NOT_ENOUGH_INFO"

        claims.append(claim)
        labels.append(label)

embeddings = model.encode(
    claims,
    batch_size=64,
    show_progress_bar=True,
    convert_to_numpy=True,
    normalize_embeddings=True,
)

np.save(OUTPUT_PATH, embeddings)
np.save("scifact_embedding\\labels.npy", np.array(labels))

print(f"Embeddings shape: {embeddings.shape}")
print(f"Total claims processed: {len(claims)}")
