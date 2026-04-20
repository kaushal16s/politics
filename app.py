import pandas as pd
import streamlit as st

from rag import generate_answer, get_news, retrieve_context


st.set_page_config(page_title="TN Election Insight", layout="centered")

st.title("🗳️ Tamil Nadu Election Insight")
st.write("Ask anything about Tamil Nadu elections (2021 results) and see related recent news.")

query = st.text_input("Enter your question:")

if query:
    try:
        context = retrieve_context(query)
        answer = generate_answer(query, context)
    except Exception as e:
        st.error(
            "Failed to generate an answer. Set `GROQ_API_KEY` via Streamlit secrets (Cloud) or an environment variable (local)."
        )
        st.exception(e)
        st.stop()

    st.subheader("📢 Answer (2021 Data)")
    st.write(answer)

    st.subheader("📰 Latest Updates (News)")
    try:
        news = get_news(query + " Tamil Nadu election 2026")
    except Exception:
        news = []

    if news:
        for item in news:
            st.markdown(f"**{item.get('title', 'Untitled')}**")
            st.write(f"Source: {item.get('source', 'Unknown')}")
            link = item.get("link")
            if link:
                st.markdown(f"[Read more]({link})")
            st.markdown("---")
    else:
        st.write("No latest updates found (or `NEWSDATA_API_KEY` not set).")

    st.subheader("📊 Vote Comparison")
    try:
        data = context[0]

        names = [
            f"{data['winner']} ({data['candidates'][0]['party']})",
            f"{data['runner_up']} ({data['candidates'][1]['party']})",
        ]

        votes = [data["winner_votes"], data["runner_votes"]]

        chart_data = pd.DataFrame({"Candidate": names, "Votes": votes})
        st.bar_chart(chart_data.set_index("Candidate"))
    except Exception:
        st.warning("Chart not available for this query.")

st.markdown("---")
st.caption("Informational tool based on available data.")
