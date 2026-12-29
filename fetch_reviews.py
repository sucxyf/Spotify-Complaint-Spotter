# MILESTONE 1: Pull real, live Spotify complaints from Google Play
# ----------------------------------------------------------------
# "from ... import ..." loads our free helper tool (like opening a Figma plugin)
from google_play_scraper import Sort, reviews

# 1. Store Spotify's official Google Play ID in a variable
app_id = "com.spotify.music"

print("Fetching live Spotify reviews from Google Play...\n")

# 2. Ask Google Play for the 30 newest English reviews
#    "review_list" comes back as a Python LIST (a collection of review cards)
review_list, _ = reviews(
    app_id,
    lang="en",
    country="us",
    sort=Sort.NEWEST,
    count=30,
)

complaint_count = 0

# 3. Loop through each review card one by one
#    Each "review" is a DICTIONARY (labeled fields, like properties on a design card)
for review in review_list:
    stars = review["score"]          # Number from 1 to 5
    date = review["at"].date()       # Date the user posted it
    comment = review["content"]      # What the user actually wrote

    # 4. We only care about unhappy users (1-star or 2-star reviews)
    if stars <= 2 and comment:
        complaint_count += 1
        print(f"Complaint #{complaint_count} | {stars} Star(s) | Date: {date}")
        print(f"User said: {comment}")
        print("-" * 60)

print(f"\nDone! Found {complaint_count} real complaints out of {len(review_list)} recent reviews.")
