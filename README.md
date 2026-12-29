# 🎧 Spotify Complaint Spotter

An AI-powered **UX Research & Bug-Spike Assistant** built in Python at **\$0 cost**.

🔗 **Live App:** https://spotify-complaint-spotter.streamlit.app/  
💻 **Repository:** https://github.com/sucxyf/Spotify-Complaint-Spotter

Product designers and app teams don't have time to manually read hundreds of 1-star and 2-star app reviews every week—and pasting them one by one into a chat tool doesn't track trends over time. This app solves that end-to-end:

1. **Collects** live 1-star & 2-star reviews from the Google Play Store (**Spotify**).
2. **Labels** each complaint into strict, predictable UX fields using **Gemini AI** (`issue_type`, `screen_area`, `urgency`, `ux_summary`).
3. **Stores** results in a local **SQLite** database (`reviews.db`) with automatic deduplication so running it again never creates duplicates.
4. **Detects** complaint spikes and **evaluates** AI accuracy with a hand-labeled test suite.
5. **Visualizes** everything in an interactive, custom-themed **Streamlit** dashboard with Light & Dark modes.

---

## Design Decisions

Coming from a **design background**, I focused on making the insights scannable and calm instead of a cluttered default dashboard:

- **Full Light & Dark Mode:** Authentic Spotify-inspired dark palette (`#0F0F0F` / `#1DB954`) and an accessible light palette (`#F7F8F7` / `#158E41`).
- **Tracklist-Inspired Feedback Log:** Numbered hairline rows replace heavy boxed cards so designers can scan summaries and raw quotes quickly.
- **Audio Signal-Bar Urgency Meter:** Replaces generic pill badges with a clean 3-bar audio meter (`3 = High`, `2 = Medium`, `1 = Low`).
- **Typography:** Uses `Proxima Nova` with `Plus Jakarta Sans` fallback for crisp, geometric hierarchy.

---

## Screenshots

### Dark Mode
![Spotify Complaint Spotter — Dark Mode](screenshot-dark.png)

### Light Mode
![Spotify Complaint Spotter — Light Mode](screenshot-light.png)

---

## Architecture

```text
Google Play Reviews
       │
       ▼
collect_and_save.py  ──►  Gemini AI (Structured Output)
       │
       ▼
  reviews.db (SQLite, deduplicated)
       │
       ├──► analyze_and_eval.py  (Spike Alerts + AI Accuracy Evals)
       └──► app.py               (Interactive Streamlit UX Dashboard)
```

---

## AI Accuracy Test Results ("Evals")

A human-labeled test set of 6 tricky complaints (including vague no-detail reviews to catch urgency inflation) is included in `analyze_and_eval.py`:

| Metric | Score |
| :--- | :--- |
| **Issue Type Accuracy** | **6/6 (100%)** |
| **Urgency Accuracy** | **6/6 (100%)** |

*(Early prompt testing caught vague reviews being falsely tagged as `High` urgency; refining the prompt rubric fixed it and brought accuracy to 6/6.)*

---

## Project Files

- `fetch_reviews.py` — Milestone 1: Fetch live Spotify complaints from Google Play.
- `label_review.py` — Milestone 2: Label a single complaint with Gemini AI structured output.
- `collect_and_save.py` — Milestone 3: Full pipeline (fetch → AI label → deduplicated SQLite save).
- `analyze_and_eval.py` — Milestone 4: UX breakdown, day-over-day spike detector, and AI accuracy test.
- `app.py` — Milestone 5: Interactive Streamlit web dashboard.
- `requirements.txt` — Free Python libraries needed to run the project.

---

## How to Run Locally (Free)

1. **Create & activate a virtual environment** (optional but recommended):
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```
2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Add your free Gemini API key:**
   Create a `.env` file in the project folder:
   ```text
   GEMINI_API_KEY=your_key_here
   ```
   *(Get a free key at https://aistudio.google.com/apikey — no credit card needed.)*
4. **Collect & label real complaints:**
   ```bash
   python collect_and_save.py
   ```
5. **Run the report & AI accuracy check:**
   ```bash
   python analyze_and_eval.py
   ```
6. **Launch the visual UX dashboard:**
   ```bash
   streamlit run app.py
   ```

---

## Built With (100% Free Stack)

- **Python**
- **Google Play Scraper** (`google-play-scraper`)
- **Google Gemini API** (`google-genai`, `gemini-3.5-flash-lite`)
- **Pydantic** (Structured Outputs)
- **SQLite** (built into Python)
- **Streamlit** & **Pandas** (Dashboard UI)
