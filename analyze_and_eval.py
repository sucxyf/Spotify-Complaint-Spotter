# MILESTONE 4: Complaint Breakdown, Spike Spotter & AI Accuracy Test
# ------------------------------------------------------------------
# This script does TWO super important AI Engineering jobs:
#   1. Reads your saved reviews.db and counts patterns + checks for spikes
#   2. Grades the AI on tricky test reviews ("Evals") to measure accuracy

import sqlite3
from collections import Counter

from collect_and_save import DB_FILE, label_complaint


# --- PART 1: COUNT PATTERNS & CHECK FOR SPIKES ---
def print_ux_report(db_file: str) -> None:
    conn = sqlite3.connect(db_file)
    rows = conn.execute(
        "SELECT review_date, issue_type, screen_area, urgency, ux_summary FROM complaints"
    ).fetchall()
    conn.close()

    if not rows:
        print("No complaints found in reviews.db yet. Run collect_and_save.py first!")
        return

    total = len(rows)
    dates = sorted({row[0] for row in rows})
    issue_counts = Counter(row[1] for row in rows)
    urgency_counts = Counter(row[3] for row in rows)
    screen_counts = Counter(row[2] for row in rows)

    print("=" * 60)
    print(f"SPOTIFY UX COMPLAINT REPORT ({total} saved complaints)")
    print(f"Dates covered: {dates[0]} to {dates[-1]}")
    print("=" * 60)

    print("\nTop Issue Types:")
    for issue, count in issue_counts.most_common():
        pct = round((count / total) * 100)
        print(f"  - {issue:<20} {count} ({pct}%)")

    print("\nUrgency Breakdown:")
    for level in ["High", "Medium", "Low"]:
        count = urgency_counts.get(level, 0)
        pct = round((count / total) * 100)
        print(f"  - {level:<8} {count} ({pct}%)")

    print("\nMost Mentioned Areas:")
    for area, count in screen_counts.most_common(5):
        print(f"  - {area:<25} {count}")

    # Spike checker: compare the newest date against earlier dates
    print("\nSpike Alert Check:")
    if len(dates) < 2:
        print(
            "  [i] All saved reviews are from 1 date so far. "
            "Run collect_and_save.py on a second day (or fetch more reviews) "
            "to unlock day-over-day spike alerts!"
        )
    else:
        latest_date = dates[-1]
        earlier_days = len(dates) - 1

        latest_issues = Counter(row[1] for row in rows if row[0] == latest_date)
        earlier_issues = Counter(row[1] for row in rows if row[0] != latest_date)

        found_spike = False
        for issue, today_count in latest_issues.items():
            daily_avg = earlier_issues.get(issue, 0) / earlier_days
            if daily_avg > 0 and today_count >= daily_avg * 2:
                ratio = round(today_count / daily_avg, 1)
                print(
                    f"  [!] SPIKE: '{issue}' jumped {ratio}x on {latest_date} "
                    f"({today_count} today vs {daily_avg:.1f}/day earlier)"
                )
                found_spike = True
        if not found_spike:
            print("  [ok] No unusual complaint spikes detected.")


# --- PART 2: MINI AI ACCURACY TEST ("EVALS") ---
# Hand-labeled by a human designer to check if the AI tags reliably.
TEST_CASES = [
    {
        "text": "App crashes every single time I open my Liked Songs playlist.",
        "expected_type": "Bug / Crash",
        "expected_urgency": "High",
    },
    {
        "text": "Too many loud 30-second ads after every single song on the free plan.",
        "expected_type": "Pricing / Ads",
        "expected_urgency": "Medium",
    },
    {
        "text": "Where did the repeat button go?! I spent 5 minutes clicking around and still cannot find it.",
        "expected_type": "Confusing UX",
        "expected_urgency": "Medium",
    },
    {
        "text": "Takes almost 20 seconds to load search results on good Wi-Fi.",
        "expected_type": "Slow Performance",
        "expected_urgency": "Medium",
    },
    {
        "text": "Please add a sleep timer directly on the mini player.",
        "expected_type": "Feature Request",
        "expected_urgency": "Low",
    },
    {
        "text": "Worst app ever, total garbage!",
        "expected_type": "Other",
        "expected_urgency": "Low",   # Vague review -> must NOT be marked High!
    },
]


def run_ai_eval() -> None:
    print("\n" + "=" * 60)
    print(f"AI ACCURACY SCORECARD ({len(TEST_CASES)} hand-labeled test reviews)")
    print("=" * 60)

    type_correct = 0
    urgency_correct = 0

    for i, case in enumerate(TEST_CASES, start=1):
        pred = label_complaint(case["text"])
        t_ok = pred.issue_type == case["expected_type"]
        u_ok = pred.urgency == case["expected_urgency"]

        if t_ok:
            type_correct += 1
        if u_ok:
            urgency_correct += 1

        status = "PASS" if (t_ok and u_ok) else "CHECK"
        print(f"\nTest #{i} [{status}]: \"{case['text']}\"")
        print(
            f"  Issue Type : AI={pred.issue_type:<18} | Expected={case['expected_type']}"
        )
        print(
            f"  Urgency    : AI={pred.urgency:<18} | Expected={case['expected_urgency']}"
        )

    total = len(TEST_CASES)
    print("\n--- ACCURACY SUMMARY ---")
    print(f"Issue Type accuracy : {type_correct}/{total} ({round(type_correct / total * 100)}%)")
    print(f"Urgency accuracy    : {urgency_correct}/{total} ({round(urgency_correct / total * 100)}%)")


if __name__ == "__main__":
    print_ux_report(DB_FILE)
    run_ai_eval()
