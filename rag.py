import os
import numpy as np
import faiss
from groq import Groq
from sentence_transformers import SentenceTransformer
from dotenv import load_dotenv
import requests

load_dotenv()

# Groq client
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# Embedding model
embed_model = SentenceTransformer('all-MiniLM-L6-v2')

# Load FAISS index + docs
index = faiss.read_index("index.faiss")
docs = np.load("docs.npy", allow_pickle=True)


def get_news(query):
    url = "https://newsdata.io/api/1/news"
    params = {
        "apikey": "pub_640abaa8b413499584d45ba4465846ac",
        "q": query,
        "language": "en"
    }

    res = requests.get(url, params=params)
    data = res.json()

    articles = []

    if "results" in data:
        for item in data["results"][:5]:
            articles.append({
                "title": item.get("title"),
                "source": item.get("source_id"),
                "link": item.get("link")
            })

    return articles

# ✅ REQUIRED FUNCTION
def retrieve_context(query):
    query_embedding = embed_model.encode([query], convert_to_numpy=True)
    query_embedding = query_embedding.astype("float32")

    distances, indices = index.search(query_embedding, k=3)

    return [docs[i] for i in indices[0]]


# ✅ REQUIRED FUNCTION
def generate_answer(query, context):

    prompt = f"""
You are a Tamil Nadu election analyst.

Use ONLY the provided data.

Return:
- Constituency
- Winner
- Winner Votes
- Runner-up
- Runner Votes
- Vote Margin
 Also give the latest news of election 2026
Data:
{context}

Question:
{query}
"""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}]
    )

    return response.choices[0].message.content