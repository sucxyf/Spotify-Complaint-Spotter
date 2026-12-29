# MILESTONE 3: Connect fetching + AI labeling + saving to a database
# ------------------------------------------------------------------
# This script:
#   1. Opens (or creates) a smart table file called "reviews.db"
#   2. Fetches real 1-star & 2-star Spotify reviews from Google Play
#   3. Skips any review we already saved (no duplicates!)
#   4. Asks Gemini AI to label each new complaint
#   5. Saves the labeled complaint into reviews.db

import os
import sqlite3
from datetime import datetime
from dotenv import load_dotenv
from google import genai
from google_play_scraper import Sort, reviews
from pydantic import BaseModel

# --- SETTINGS ---
APP_ID = "com.spotify.music"
DB_FILE = "reviews.db"
FETCH_COUNT = 60          # How many newest reviews to grab from Google Play
MAX_NEW_TO_LABEL = 10     # Keep each run fast & friendly on the free AI tier

# --- LOAD SECRET API KEY ---
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key or api_key == "PASTE_YOUR_KEY_HERE":
    print("Oops! Please paste your real Gemini API key inside the .env file first.")
    raise SystemExit()

client = genai.Client(api_key=api_key)


# --- DEFINE THE AI LABEL CARD ---
class ComplaintLabel(BaseModel):
    issue_type: str      # Bug / Crash, Confusing UX, Pricing / Ads, Slow Performance, Feature Request, Other
    screen_area: str     # e.g. Login, Homepage, Search, Playback, Playlist, Checkout
    urgency: str         # Low, Medium, or High
    ux_summary: str      # 1 short sentence a designer can act on


# --- STEP 1: PREPARE THE DATABASE ("SMART SPREADSHEET") ---
def setup_database(conn: sqlite3.Connection) -> None:
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS complaints (
            review_id TEXT PRIMARY KEY,
            app_id TEXT,
            stars INTEGER,
            review_date TEXT,
            comment TEXT,
            issue_type TEXT,
            screen_area TEXT,
            urgency TEXT,
            ux_summary TEXT,
            saved_at TEXT
        )
        """
    )
    conn.commit()


def review_already_saved(conn: sqlite3.Connection, review_id: str) -> bool:
    cursor = conn.cursor()
    cursor.execute("SELECT 1 FROM complaints WHERE review_id = ?", (review_id,))
    return cursor.fetchone() is not None


# --- STEP 2: ASK GEMINI AI TO LABEL ONE COMPLAINT ---
def label_complaint(review_text: str) -> ComplaintLabel:
    prompt = f"""
    You are a UX research assistant analyzing a 1-star or 2-star app review.
    Fill out the label fields based ONLY on what the user wrote.

    For issue_type, pick ONE of:
    - Bug / Crash
    - Confusing UX
    - Pricing / Ads
    - Slow Performance
    - Feature Request
    - Other

    For urgency, pick ONE of: Low, Medium, High.
    - High: Blocks the user from using the app, causes data loss, or involves unfair/unexpected billing.
    - Medium: Noticeable annoyance or degraded experience, but the app still works.
    - Low: Minor issue, feature wish, OR a vague complaint with no specific details.

    User review:
    \"\"\"{review_text}\"\"\"
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "response_schema": ComplaintLabel,
        },
    )
    return response.parsed


# --- STEP 3: PUT IT ALL TOGETHER ---
def main() -> None:
    conn = sqlite3.connect(DB_FILE)
    setup_database(conn)

    print(f"Fetching {FETCH_COUNT} recent Spotify reviews from Google Play...")
    review_list, _ = reviews(
        APP_ID,
        lang="en",
        country="us",
        sort=Sort.NEWEST,
        count=FETCH_COUNT,
    )

    saved_count = 0
    skipped_count = 0
    failed_count = 0

    for review in review_list:
        if saved_count >= MAX_NEW_TO_LABEL:
            break

        stars = review["score"]
        comment = (review.get("content") or "").strip()
        review_id = review["reviewId"]
        review_date = str(review["at"].date())

        # Only keep unhappy reviews (1 or 2 stars) with actual text
        if stars > 2 or not comment:
            continue

        # Skip if we already saved this exact review before
        if review_already_saved(conn, review_id):
            skipped_count += 1
            continue

        # Use try/except so one weird review doesn't crash the whole program
        try:
            label = label_complaint(comment)

            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO complaints (
                    review_id, app_id, stars, review_date, comment,
                    issue_type, screen_area, urgency, ux_summary, saved_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    review_id,
                    APP_ID,
                    stars,
                    review_date,
                    comment,
                    label.issue_type,
                    label.screen_area,
                    label.urgency,
                    label.ux_summary,
                    datetime.now().isoformat(timespec="seconds"),
                ),
            )
            conn.commit()
            saved_count += 1
            print(
                f"  [+] Saved #{saved_count}: [{label.urgency}] "
                f"{label.issue_type} ({label.screen_area}) — {label.ux_summary}"
            )
        except Exception as err:
            failed_count += 1
            print(f"  [!] Skipped one review due to an error: {err}")

    # Count total rows currently inside reviews.db
    total_in_db = conn.execute("SELECT COUNT(*) FROM complaints").fetchone()[0]
    conn.close()

    print("\n--- RUN SUMMARY ---")
    print(f"New complaints saved : {saved_count}")
    print(f"Duplicates skipped   : {skipped_count}")
    print(f"Errors skipped       : {failed_count}")
    print(f"Total in {DB_FILE}  : {total_in_db}")


if __name__ == "__main__":
    main()
