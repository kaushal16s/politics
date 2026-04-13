import json
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer

model = SentenceTransformer('all-MiniLM-L6-v2')

with open("tn_clean.json") as f:
    data = json.load(f)

# Convert each entry into text
texts = [
    f"{d['constituency']} winner {d['winner']} margin {d['margin']}"
    for d in data
]

# ✅ Create embeddings (ensure numpy + float32)
embeddings = model.encode(texts, convert_to_numpy=True)
embeddings = embeddings.astype("float32")

# ✅ Create FAISS index
dimension = embeddings.shape[1]
index = faiss.IndexFlatL2(dimension)

# ✅ Add embeddings
index.add(np.ascontiguousarray(embeddings))

# Save
faiss.write_index(index, "index.faiss")
np.save("docs.npy", data, allow_pickle=True)

print("✅ Embeddings ready")