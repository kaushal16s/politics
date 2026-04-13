import streamlit as st
from rag import retrieve_context, generate_answer, get_news
import pandas as pd

st.set_page_config(page_title="TN Election Insight")

st.title("🗳️ Tamil Nadu Election Insight")
st.write("Ask anything about TN elections")

query = st.text_input("Enter your question:")

if query:


    context = retrieve_context(query)
    answer = generate_answer(query, context)

    st.subheader("📢 Answer (2021 Data)")
    st.write(answer)

    
    st.subheader("📰 Latest 2026 Updates")

    news = get_news(query + " Tamil Nadu election 2026")

    if news:
        for n in news:
            st.markdown(f"**{n['title']}**")
            st.write(f"Source: {n['source']}")
            st.markdown(f"[Read more]({n['link']})")
            st.markdown("---")
    else:
        st.write("No latest updates found")

    # 🔹 CHART
    st.subheader("📊 Vote Comparison")

    try:
        data = context[0]

        names = [
            f"{data['winner']} ({data['candidates'][0]['party']})",
            f"{data['runner_up']} ({data['candidates'][1]['party']})"
        ]

        votes = [
            data["winner_votes"],
            data["runner_votes"]
        ]

        chart_data = pd.DataFrame({
            "Candidate": names,
            "Votes": votes
        })

        st.bar_chart(chart_data.set_index("Candidate"))

    except:
        st.warning("Chart not available")

st.markdown("---")
st.caption("⚠️ Informational tool. Based on available data.")