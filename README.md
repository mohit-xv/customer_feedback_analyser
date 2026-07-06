# Customer Feedback Analyser

A small full-stack app that uses Google's Gemini API to analyse customer reviews — it labels each review as **positive / negative / neutral**, scores it from **1–5**, and tags it with a **theme** (e.g. delivery, taste, price, service, quality).

It has two parts:
- **`api.py`** — a FastAPI backend that calls Gemini and saves every analysed review to a local SQLite database (`feedback.db`).
- **`app.py`** — a Streamlit dashboard where you paste reviews, click Analyze, and see a results table + summary. The frontend never calls Gemini directly — it only talks to the backend.

## Why

Useful for a small business owner who collects customer reviews (from email, forms, etc.) and wants a quick sentiment/theme breakdown without manually reading through all of them.

## Tech stack

- [FastAPI](https://fastapi.tiangolo.com/) — backend API
- [Streamlit](https://streamlit.io/) — frontend dashboard
- [google-genai](https://pypi.org/project/google-genai/) — Gemini API client
- SQLite — local storage for analysed reviews
- [uv](https://docs.astral.sh/uv/) — dependency management

## How it works

```mermaid
flowchart TD
    A[User pastes reviews in Streamlit dashboard] --> B[app.py sends one POST /analyze request per review]
    B --> C[api.py - FastAPI backend]
    C --> D[Gemini API analyses the review]
    D --> E[Backend saves label, score, theme to feedback.db]
    E --> F[Backend returns analysis to app.py]
    F --> G[Dashboard shows results table + summary]
    G --> H[User clicks Save Report to download CSV]
```

## Setup

**Requirements:** Python 3.14+, [uv](https://docs.astral.sh/uv/getting-started/installation/), and a [Google Gemini API key](https://aistudio.google.com/apikey).

1. Clone the repo and install dependencies:
   ```bash
   git clone https://github.com/mohit-xv/customer_feedback_analyser.git
   cd customer_feedback_analyser
   uv sync
   ```

2. Create a `.env` file in the project root with your Gemini API key:
   ```
   GOOGLE_API_KEY=your_api_key_here
   ```
   This file is git-ignored and should never be committed.

## Running the app

You need **two terminals**, both running from the project root.

**Terminal 1 — start the backend:**
```bash
uv run fastapi run api.py
```
Backend runs at `http://127.0.0.1:8000` (interactive docs at `/docs`).

**Terminal 2 — start the frontend:**
```bash
uv run streamlit run app.py
```
Dashboard opens at `http://127.0.0.1:8501`.

## Usage

1. Open the Streamlit dashboard in your browser.
2. Paste one or more customer reviews into the text box, one review per line.
3. Click **Analyze** — each review is sent to the backend, analysed by Gemini, and saved to `feedback.db`.
4. View the results table and summary (average score, sentiment breakdown, top theme).
5. Click **Save Report** to download the results as a CSV file.

## Project structure

```
├── api.py          # FastAPI backend — calls Gemini, saves results to SQLite
├── app.py          # Streamlit frontend — dashboard UI
├── database.py     # SQLite helper functions (init, save, load)
├── main.py         # entry point stub
├── feedback.db     # SQLite database (created automatically, git-ignored)
└── .env            # Gemini API key (git-ignored, not committed)
```
