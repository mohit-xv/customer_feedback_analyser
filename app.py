"""
The frontend: a Streamlit dashboard for a business owner.

Paste customer reviews (one per line), click Analyze, and see the results.
This app does NOT call Gemini directly. It calls OUR OWN backend (api.py),
exactly the way we called external APIs in Lesson 9.

Run it (in a SECOND terminal, while api.py is also running):
uv run streamlit run app.py
"""
import altair as alt
import pandas as pd
import requests
import streamlit as st
from database import init_db, load_history

init_db()

API_URL = "http://127.0.0.1:8000/analyze"

st.set_page_config(page_title="Customer Feedback Analyser", page_icon="📋", layout="wide")
st.title("Customer Feedback Analyser")

analyze_tab, history_tab = st.tabs(["Analyze", "History"])

with analyze_tab:
    reviews_text = st.text_area("Paste customer reviews (one per line)")
    uploaded_file = st.file_uploader(
        "...or upload a .txt/.csv file (one review per line)", type=["txt", "csv"]
    )

    if st.button("Analyze"):
        reviews = [line.strip() for line in reviews_text.splitlines() if line.strip()]
        if uploaded_file is not None:
            file_text = uploaded_file.read().decode("utf-8")
            reviews += [line.strip() for line in file_text.splitlines() if line.strip()]

        if not reviews:
            st.warning("Please paste or upload at least one review.")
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

        filter_col, search_col = st.columns([1, 2])
        label_filter = filter_col.multiselect(
            "Filter by sentiment", sorted(df["label"].unique()), default=sorted(df["label"].unique())
        )
        search_term = search_col.text_input("Search reviews")

        filtered = df[df["label"].isin(label_filter)]
        if search_term:
            filtered = filtered[filtered["review"].str.contains(search_term, case=False, na=False)]

        st.dataframe(filtered, use_container_width=True)

        valid = df[df["label"] != "error"]
        if not valid.empty:
            st.subheader("Summary")
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Total reviews", len(valid))
            col2.metric("Average score", round(valid["score"].mean(), 2))
            col3.metric("Positive", int((valid["label"] == "positive").sum()))
            col4.metric("Negative", int((valid["label"] == "negative").sum()))

            chart_col1, chart_col2 = st.columns(2)
            with chart_col1:
                st.write("**Sentiment breakdown**")
                sentiment_counts = valid["label"].value_counts().reset_index()
                sentiment_counts.columns = ["label", "count"]
                pie = (
                    alt.Chart(sentiment_counts)
                    .mark_arc()
                    .encode(theta="count", color="label", tooltip=["label", "count"])
                )
                st.altair_chart(pie, use_container_width=True)
            with chart_col2:
                st.write("**Top themes**")
                st.bar_chart(valid["theme"].value_counts())

        st.download_button(
            "Save Report",
            data=df.to_csv(index=False),
            file_name="feedback_report.csv",
            mime="text/csv",
        )

with history_tab:
    st.subheader("All-time history")
    history = load_history()

    if not history:
        st.info("No reviews analyzed yet.")
    else:
        hist_df = pd.DataFrame(history)
        st.dataframe(hist_df, use_container_width=True)
        st.download_button(
            "Download full history",
            data=hist_df.to_csv(index=False),
            file_name="feedback_history.csv",
            mime="text/csv",
        )
