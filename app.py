"""
The frontend: a Streamlit dashboard for a business owner.

Paste customer reviews (one per line), click Analyze, and see the results.
This app does NOT call Gemini directly. It calls OUR OWN backend (api.py),
exactly the way we called external APIs in Lesson 9.

Run it (in a SECOND terminal, while api.py is also running):
uv run streamlit run app.py
"""
import pandas as pd
import requests
import streamlit as st
from database import init_db, save_results, load_history, DB_FILE

init_db()

API_URL = "http://127.0.0.1:8000/analyze"

st.set_page_config(page_title="Customer Feedback Analyser", page_icon="📋")
st.title("Customer Feedback Analyser")

reviews_text = st.text_area("Paste customer reviews (one per line)")

if st.button("Analyze"):
    reviews = [line.strip() for line in reviews_text.splitlines() if line.strip()]

    if not reviews:
        st.warning("Please paste at least one review.")
    else:
        results = []
        with st.spinner(f"Analyzing {len(reviews)} review(s)..."):
            for review in reviews:
                try:
                    response = requests.post(API_URL, json={"text": review})
                except requests.exceptions.ConnectionError:
                    st.error("Could not reach the backend. Is api.py running?")
                    st.stop()

                if response.status_code == 200:
                    data = response.json()
                    results.append({
                        "review": review,
                        "label": data["label"],
                        "score": data["score"],
                        "theme": data["theme"],
                    })
                else:
                    results.append({
                        "review": review,
                        "label": "error",
                        "score": None,
                        "theme": response.text,
                    })

        st.session_state["results"] = results

if "results" in st.session_state:
    df = pd.DataFrame(st.session_state["results"])

    st.subheader("Results")
    st.dataframe(df, use_container_width=True)

    valid = df[df["label"] != "error"]
    if not valid.empty:
        st.subheader("Summary")
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total reviews", len(valid))
        col2.metric("Average score", round(valid["score"].mean(), 2))
        col3.metric("Positive", int((valid["label"] == "positive").sum()))
        col4.metric("Negative", int((valid["label"] == "negative").sum()))

        st.bar_chart(valid["label"].value_counts())
        st.write("**Top theme:**", valid["theme"].mode()[0])

    st.download_button(
        "Save Report",
        data=df.to_csv(index=False),
        file_name="feedback_report.csv",
        mime="text/csv",
    )
