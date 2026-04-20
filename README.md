# 🗳️ Tamil Nadu Election Insight - Project Workflow

This document provides a complete overview of the project's data flow and explains the responsibilities of each file within the pipeline. This project follows a Retrieval-Augmented Generation (RAG) architecture to enable AI-powered questioning on election data.

## 🔄 Project Data Flow

The project's pipeline operates in four major stages:

1. **Extraction:** Raw PDF files of election results are parsed and converted to structured JSON formats.
2. **Cleaning:** The JSON is processed to calculate margins, identify the top candidates (winners and runner-ups), and filter out unnecessary noise.
3. **Vectorization:** Clean data entries are embedded into vectors using SentenceTransformers and indexed using FAISS for fast, semantic retrieval.
4. **Retrieval & Answer Generation:** A user's natural language query searches the FAISS index for relevant statistics. This data is fed to an LLM via the Groq API to generate an accurate and contextual final response.

---

## 📂 File Breakdown & Responsibilities

### 1. `extract_data.py` (Data Extraction)
- **Purpose:** Extracts raw text from election result PDFs (e.g., `data/10- Detailed Results.pdf`).
- **How it works:** It uses the `pdfplumber` library to read document pages. It employs regex patterns to locate constituency names and candidate table rows, extracting the candidate names, political party affiliations, and their total votes.
- **Data Output:** Saves all extraction results into **`tn_complete.json`**.

### 2. `clean_data.py` (Data Processing)
- **Purpose:** Cleans and processes the raw JSON data to prepare the core insights for the model.
- **How it works:** It reads `tn_complete.json`, sorts the candidates by vote counts, and determines the ultimate winner and runner-up for each constituency. It also calculates the final victory margin.
- **Data Output:** The focused and statistically calculated data is saved to **`tn_clean.json`**.

### 3. `embed.py` (Vector Search Setup)
- **Purpose:** Builds the searchable vector index required for the Retrieval stage of the RAG pipeline.
- **How it works:** It utilizes the `SentenceTransformer` model (`all-MiniLM-L6-v2`) to turn constituency insights from `tn_clean.json` (such as *"gummidipoondi winner Govindarajan T.J margin 50938"*) into numerical mathematical vectors (embeddings). These embeddings are then stored in a FAISS index.
- **Data Output:** Generates **`index.faiss`** (the search index) and saves the underlying documents array to **`docs.npy`**.

### 4. `rag.py` (The AI Engine)
- **Purpose:** Connects vector search, Large Language Models, and external APIs.
- **How it works:** Contains three core logic functions:
  - `retrieve_context(query)`: Takes the user's input, converts it to an embedding, and quickly looks up the nearest constituency matches inside the FAISS index.
  - `generate_answer(query, context)`: Passes the retrieved vector data to the LLM (powered by Groq) acting as an expert election analyst to construct a human-readable summary.
  - `get_news(query)`: Reaches out to the external `newsdata.io` API to retrieve the latest, up-to-date election news.

### 5. `app.py` (The Frontend Interface)
- **Purpose:** Hosts the Streamlit application to render the visual UI and make the system interactive.
- **How it works:** It provides the user input textbox and orchestrates calls to the functions within `rag.py`. It renders the LLM-generated answer, displays fetched news articles with links, and utilizes Streamlit's charting functionality to plot bar charts comparing the top candidates' votes.

---

## Streamlit Deployment (Local + Cloud)

### Run locally

1. Install deps:
   - `pip install -r requirements.txt`
2. Set env vars (PowerShell example):
   - `$env:GROQ_API_KEY="..."`
   - `$env:NEWSDATA_API_KEY="..."` (optional; without it, news will be skipped)
3. Start Streamlit:
   - `streamlit run streamlit_app.py`

### Deploy on Streamlit Community Cloud

1. Push this repo to GitHub (don’t commit `.env`).
2. In Streamlit Cloud: **Create app** → select the repo → set **Main file path** to `streamlit_app.py` (or `app.py`).
3. Add secrets in **App settings → Secrets**:
   - `GROQ_API_KEY = "..."`
   - `NEWSDATA_API_KEY = "..."` (optional)
4. Ensure these files are included in the repo so the app can start:
   - `index.faiss`
   - `docs.npy`
