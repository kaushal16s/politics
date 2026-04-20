import os
from functools import lru_cache

import faiss
import numpy as np
import requests
from dotenv import load_dotenv
from groq import Groq
from sentence_transformers import SentenceTransformer

load_dotenv()


def _get_secret(name: str):
    value = os.getenv(name)
    if value:
        return value
    try:
        import streamlit as st  # type: ignore

        if name in st.secrets:
            return str(st.secrets[name])
    except Exception:
        pass
    return None


def _cache_resource(fn):
    try:
        import streamlit as st  # type: ignore

        return st.cache_resource(show_spinner=False)(fn)
    except Exception:
        return lru_cache(maxsize=1)(fn)


@_cache_resource
def _get_embed_model():
    return SentenceTransformer("all-MiniLM-L6-v2")


@_cache_resource
def _get_index_and_docs():
    index = faiss.read_index("index.faiss")
    docs = np.load("docs.npy", allow_pickle=True)
    return index, docs


@_cache_resource
def _get_groq_client():
    api_key = _get_secret("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY is not set")
    return Groq(api_key=api_key)


def get_news(query: str):
    api_key = _get_secret("NEWSDATA_API_KEY")
    if not api_key:
        return []

    url = "https://newsdata.io/api/1/news"
    params = {"apikey": api_key, "q": query, "language": "en"}

    res = requests.get(url, params=params, timeout=15)
    res.raise_for_status()
    data = res.json()

    articles = []
    if "results" in data:
        for item in data["results"][:5]:
            articles.append(
                {
                    "title": item.get("title"),
                    "source": item.get("source_id"),
                    "link": item.get("link"),
                }
            )
    return articles


def retrieve_context(query: str):
    embed_model = _get_embed_model()
    index, docs = _get_index_and_docs()

    query_embedding = embed_model.encode([query], convert_to_numpy=True).astype("float32")
    _, indices = index.search(query_embedding, k=3)
    return [docs[i] for i in indices[0]]


def generate_answer(query: str, context):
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

Data:
{context}

Question:
{query}
"""

    client = _get_groq_client()
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant", messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content
