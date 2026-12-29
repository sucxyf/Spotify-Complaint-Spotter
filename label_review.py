# MILESTONE 2: Teach Gemini AI to label ONE user complaint neatly
# ------------------------------------------------------------------
import os
from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel

# 1. Load your secret API key from the .env file
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key or api_key == "PASTE_YOUR_KEY_HERE":
    print("Oops! Please paste your real Gemini API key inside the .env file first.")
    raise SystemExit()

# 2. Define the exact "label card" we want the AI to fill out
#    (Just like fields on a design component!)
class ComplaintLabel(BaseModel):
    issue_type: str      # e.g. Bug / Crash, Confusing UX, Pricing / Ads, Slow Performance, Feature Request
    screen_area: str     # e.g. Login, Home Feed, Search, Playback, Checkout
    urgency: str         # Low, Medium, or High
    ux_summary: str      # 1 short sentence a designer can act on

# 3. Put our reusable AI-labeling job inside a Python FUNCTION ("def")
def label_complaint(review_text: str) -> ComplaintLabel:
    client = genai.Client(api_key=api_key)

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

# 4. Test it on ONE real Spotify complaint we pulled in Milestone 1!
sample_review = (
    "it's not working the homepage says 'try again' and when I click it it's not working"
)

print("Sending one review to Gemini AI...\n")
result = label_complaint(sample_review)

print("AI Label Card:")
print(f"  Issue Type  : {result.issue_type}")
print(f"  Screen Area : {result.screen_area}")
print(f"  Urgency     : {result.urgency}")
print(f"  UX Summary  : {result.ux_summary}")
