import json
import os
import tarfile

import numpy as np

DATA_ARCHIVE = "scifact_embedding\\data.tar.gz"
DATA_DIR = "scifact_embedding\\data"
INPUT_PATH = os.path.join(DATA_DIR, "claims_train.jsonl")
CLAIMS_OUTPUT_PATH = "scifact_embedding\\claims.npy"


def ensure_data_extracted() -> None:
    if os.path.exists(INPUT_PATH):
        return
    if not os.path.exists(DATA_ARCHIVE):
        raise FileNotFoundError(f"Missing dataset archive: {DATA_ARCHIVE}")

    os.makedirs(DATA_DIR, exist_ok=True)
    with tarfile.open(DATA_ARCHIVE, "r:gz") as tar:
        tar.extractall(path="scifact_embedding")


ensure_data_extracted()

claims = []

with open(INPUT_PATH, "r", encoding="utf-8") as f:
    for line in f:
        item = json.loads(line)
        claim = item.get("claim")
        if claim is None:
            continue
        claims.append(claim)

np.save(CLAIMS_OUTPUT_PATH, np.array(claims, dtype=object))

print(f"Saved {len(claims)} claims to {CLAIMS_OUTPUT_PATH}")
