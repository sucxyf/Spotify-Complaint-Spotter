# MILESTONE 5 (EDITORIAL REDESIGN): Spotify-Inspired UX Research Dashboard
# ------------------------------------------------------------------
# Features:
#   - Full Light & Dark mode toggle in the sidebar
#   - Clean hairline tracklist-inspired layout (zero thick left stripes)
#   - Audio-bar signal meter for urgency (zero tinted pill badges)
#   - Proxima Nova typography with Plus Jakarta Sans fallback
#
# To launch this dashboard in your web browser, run:
#   streamlit run app.py

import html
import sqlite3
from collections import Counter

import altair as alt
import pandas as pd
import streamlit as st

from collect_and_save import DB_FILE, main as fetch_and_save_new_reviews

# --- PAGE SETUP ---
st.set_page_config(
    page_title="Complaint Spotter — UX Research",
    page_icon="🎧",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- SIDEBAR THEME SWITCH (before CSS renders) ---
with st.sidebar:
    theme_choice = st.radio(
        "Appearance",
        ["Dark", "Light"],
        horizontal=True,
        label_visibility="collapsed",
    )

is_dark = theme_choice == "Dark"

# --- AUTHENTIC SPOTIFY PALETTES (DARK & LIGHT) ---
if is_dark:
    BG = "#0F0F0F"
    SIDEBAR_BG = "#090909"
    SURFACE = "#161616"
    SURFACE_HOVER = "#1E1E1E"
    LINE = "#262626"
    TEXT = "#FFFFFF"
    TEXT_MUTED = "#9A9A9A"
    ACCENT = "#1DB954"
    ACCENT_HOVER = "#1ED760"
    ACCENT_TEXT = "#000000"
    HIGH_COLOR = "#F0564A"
    MED_COLOR = "#EAB308"
    LOW_COLOR = "#1DB954"
    BAR_EMPTY = "#2E2E2E"
else:
    BG = "#F7F8F7"
    SIDEBAR_BG = "#FFFFFF"
    SURFACE = "#FFFFFF"
    SURFACE_HOVER = "#F1F3F1"
    LINE = "#E3E5E3"
    TEXT = "#111311"
    TEXT_MUTED = "#5F665F"
    ACCENT = "#158E41"       # Deeper Spotify green for crisp contrast on light
    ACCENT_HOVER = "#127A37"
    ACCENT_TEXT = "#FFFFFF"
    HIGH_COLOR = "#D63B30"
    MED_COLOR = "#B88400"
    LOW_COLOR = "#158E41"
    BAR_EMPTY = "#D9DCD9"

# --- GLOBAL STYLES ---
st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    html, body, .stApp, .stMarkdown, p, h1, h2, h3, h4, h5, h6, label, input, button {{
        font-family: 'Proxima Nova', 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    }}

    .stApp {{
        background-color: {BG} !important;
        color: {TEXT} !important;
    }}

    /* Preserve Streamlit Material icon fonts (fixes 'keyboard_double_arrow_left' bug) */
    [data-testid="stIconMaterial"],
    .material-symbols-rounded,
    .material-icons {{
        font-family: 'Material Symbols Rounded', 'Material Icons' !important;
    }}

    .block-container {{
        padding-top: 2.2rem;
        padding-bottom: 3.5rem;
        max-width: 1180px;
    }}

    header[data-testid="stHeader"] {{
        background: transparent !important;
    }}
    header[data-testid="stHeader"] button,
    header[data-testid="stHeader"] span {{
        color: {TEXT} !important;
    }}

    section[data-testid="stSidebar"] {{
        background-color: {SIDEBAR_BG} !important;
        border-right: 1px solid {LINE};
    }}
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] * {{
        color: {TEXT} !important;
    }}

    /* Primary action button */
    .stButton > button {{
        background-color: {ACCENT} !important;
        color: {ACCENT_TEXT} !important;
        border: none !important;
        border-radius: 999px !important;
        font-weight: 700 !important;
        font-size: 0.88rem !important;
        padding: 0.65rem 1.2rem !important;
        transition: background-color 0.15s ease, transform 0.15s ease;
    }}
    .stButton > button:hover {{
        background-color: {ACCENT_HOVER} !important;
        color: {ACCENT_TEXT} !important;
        transform: translateY(-1px);
    }}
    .stButton > button * {{
        color: {ACCENT_TEXT} !important;
    }}

    /* Force Light/Dark colors on ALL form inputs, search bar, and multiselects */
    div[data-baseweb="input"],
    div[data-baseweb="input"] > div,
    div[data-baseweb="input"] input {{
        background-color: {SURFACE} !important;
        color: {TEXT} !important;
        border-color: {LINE} !important;
        -webkit-text-fill-color: {TEXT} !important;
    }}
    div[data-baseweb="input"] input::placeholder {{
        color: {TEXT_MUTED} !important;
        -webkit-text-fill-color: {TEXT_MUTED} !important;
        opacity: 1 !important;
    }}
    div[data-baseweb="select"] > div {{
        background-color: {SURFACE} !important;
        color: {TEXT} !important;
        border-color: {LINE} !important;
    }}
    div[data-baseweb="select"] input {{
        color: {TEXT} !important;
    }}
    /* Selected tags inside multiselect */
    span[data-baseweb="tag"] {{
        background-color: {SURFACE_HOVER} !important;
        color: {TEXT} !important;
        border: 1px solid {LINE} !important;
    }}
    span[data-baseweb="tag"] * {{
        color: {TEXT} !important;
    }}
    /* Radio button active dot uses Spotify Green instead of default red */
    div[role="radiogroup"] label div:first-child {{
        accent-color: {ACCENT} !important;
    }}
    div[role="radiogroup"] [aria-checked="true"] > div:first-child {{
        border-color: {ACCENT} !important;
        background-color: {ACCENT} !important;
    }}
    /* Subtle dividers */
    hr {{
        border-color: {LINE} !important;
    }}

    /* --- HEADER --- */
    .top-header {{
        display: flex;
        align-items: flex-end;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 1rem;
        padding-bottom: 1.5rem;
        border-bottom: 1px solid {LINE};
    }}
    .eyebrow {{
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        color: {ACCENT};
        margin-bottom: 0.4rem;
    }}
    .main-title {{
        font-size: 2.35rem;
        font-weight: 800;
        letter-spacing: -0.035em;
        color: {TEXT};
        margin: 0;
        line-height: 1.05;
    }}
    .main-sub {{
        font-size: 0.94rem;
        color: {TEXT_MUTED};
        margin-top: 0.45rem;
    }}
    .status-line {{
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
        font-size: 0.8rem;
        font-weight: 600;
        color: {TEXT_MUTED};
    }}
    .status-dot {{
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background-color: {ACCENT};
    }}

    /* --- EDITORIAL KPI STRIP (no heavy boxes) --- */
    .kpi-strip {{
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        border-bottom: 1px solid {LINE};
        margin-bottom: 2rem;
    }}
    .kpi-item {{
        padding: 1.45rem 1.4rem 1.35rem 0;
        border-right: 1px solid {LINE};
        padding-left: 1.4rem;
    }}
    .kpi-item:first-child {{
        padding-left: 0;
    }}
    .kpi-item:last-child {{
        border-right: none;
    }}
    .kpi-label {{
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.09em;
        text-transform: uppercase;
        color: {TEXT_MUTED};
        margin-bottom: 0.45rem;
    }}
    .kpi-num {{
        font-size: 2rem;
        font-weight: 800;
        letter-spacing: -0.03em;
        color: {TEXT};
        line-height: 1.1;
    }}
    .kpi-note {{
        font-size: 0.78rem;
        color: {TEXT_MUTED};
        margin-top: 0.35rem;
    }}
    @media (max-width: 768px) {{
        .kpi-strip {{
            grid-template-columns: repeat(2, 1fr);
        }}
        .kpi-item {{
            border-right: none;
            padding-left: 0;
        }}
    }}

    /* --- SECTION LABEL --- */
    .section-head {{
        display: flex;
        align-items: baseline;
        justify-content: space-between;
        margin: 2rem 0 0.9rem 0;
    }}
    .section-title {{
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        color: {TEXT_MUTED};
    }}
    .section-meta {{
        font-size: 0.8rem;
        color: {TEXT_MUTED};
    }}

    /* --- CLEAN FLAT MONITOR LINE (no left stripe) --- */
    .monitor-box {{
        background: {SURFACE};
        border: 1px solid {LINE};
        border-radius: 12px;
        padding: 0.95rem 1.2rem;
        font-size: 0.9rem;
        color: {TEXT};
        display: flex;
        align-items: center;
        gap: 0.75rem;
    }}
    .monitor-dot {{
        width: 8px;
        height: 8px;
        border-radius: 50%;
        flex-shrink: 0;
    }}

    /* --- CHART HEADINGS --- */
    .chart-title {{
        font-size: 1rem;
        font-weight: 700;
        color: {TEXT};
        margin-bottom: 0.15rem;
    }}
    .chart-sub {{
        font-size: 0.82rem;
        color: {TEXT_MUTED};
        margin-bottom: 0.75rem;
    }}

    /* --- SPOTIFY TRACKLIST-STYLE COMPLAINT ROWS --- */
    .track-header {{
        display: grid;
        grid-template-columns: 44px 1.8fr 1fr 120px 100px;
        gap: 1rem;
        padding: 0.65rem 0.9rem;
        border-bottom: 1px solid {LINE};
        font-size: 0.7rem;
        font-weight: 700;
        letter-spacing: 0.09em;
        text-transform: uppercase;
        color: {TEXT_MUTED};
    }}
    .track-row {{
        display: grid;
        grid-template-columns: 44px 1.8fr 1fr 120px 100px;
        gap: 1rem;
        align-items: start;
        padding: 1.05rem 0.9rem;
        border-bottom: 1px solid {LINE};
        transition: background-color 0.15s ease;
    }}
    .track-row:hover {{
        background-color: {SURFACE_HOVER};
    }}
    .track-index {{
        font-size: 0.85rem;
        font-weight: 600;
        color: {TEXT_MUTED};
        padding-top: 0.1rem;
    }}
    .track-summary {{
        font-size: 0.94rem;
        font-weight: 600;
        color: {TEXT};
        line-height: 1.42;
    }}
    .track-quote {{
        font-size: 0.82rem;
        color: {TEXT_MUTED};
        margin-top: 0.4rem;
        line-height: 1.45;
    }}
    .track-issue {{
        font-size: 0.88rem;
        font-weight: 600;
        color: {TEXT};
    }}
    .track-area {{
        font-size: 0.78rem;
        color: {TEXT_MUTED};
        margin-top: 0.2rem;
    }}
    .signal-wrap {{
        display: flex;
        align-items: center;
        gap: 0.5rem;
        padding-top: 0.15rem;
    }}
    .signal-bars {{
        display: inline-flex;
        align-items: flex-end;
        gap: 2.5px;
        height: 13px;
    }}
    .sig-bar {{
        width: 3.5px;
        border-radius: 1.5px;
    }}
    .sig-text {{
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.02em;
    }}
    .track-meta {{
        text-align: right;
        font-size: 0.78rem;
        color: {TEXT_MUTED};
        line-height: 1.45;
    }}
    .track-stars {{
        color: {TEXT};
        letter-spacing: 1px;
        font-size: 0.75rem;
    }}

    @media (max-width: 900px) {{
        .track-header {{ display: none; }}
        .track-row {{
            grid-template-columns: 1fr;
            gap: 0.5rem;
        }}
        .track-meta {{ text-align: left; }}
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


# --- LOAD DATA ---
def load_complaints() -> pd.DataFrame:
    conn = sqlite3.connect(DB_FILE)
    try:
        df = pd.read_sql_query(
            """
            SELECT review_date, stars, issue_type, screen_area, urgency, ux_summary, comment
            FROM complaints
            ORDER BY review_date DESC, saved_at DESC
            """,
            conn,
        )
    except Exception:
        df = pd.DataFrame()
    finally:
        conn.close()
    return df


def find_spike_alerts(df: pd.DataFrame) -> list[str]:
    if df.empty:
        return []

    dates = sorted(df["review_date"].unique())
    if len(dates) < 2:
        return []

    latest_date = dates[-1]
    earlier_days = len(dates) - 1

    latest_counts = Counter(df[df["review_date"] == latest_date]["issue_type"])
    earlier_counts = Counter(df[df["review_date"] != latest_date]["issue_type"])

    alerts = []
    for issue, today_count in latest_counts.items():
        daily_avg = earlier_counts.get(issue, 0) / earlier_days
        if daily_avg > 0 and today_count >= daily_avg * 2:
            ratio = round(today_count / daily_avg, 1)
            alerts.append(
                f"<strong>{html.escape(issue)}</strong> jumped <strong>{ratio}x</strong> on "
                f"{latest_date} ({today_count} today vs {daily_avg:.1f}/day earlier)."
            )
    return alerts


def signal_meter_html(urgency: str) -> str:
    level = urgency.lower()
    if level == "high":
        active, color, label = 3, HIGH_COLOR, "High"
    elif level == "medium":
        active, color, label = 2, MED_COLOR, "Medium"
    else:
        active, color, label = 1, LOW_COLOR, "Low"

    heights = [5, 9, 13]
    bars = "".join(
        f'<span class="sig-bar" style="height:{h}px;background:{color if i < active else BAR_EMPTY};"></span>'
        for i, h in enumerate(heights)
    )
    return (
        f'<div class="signal-wrap">'
        f'<span class="signal-bars">{bars}</span>'
        f'<span class="sig-text" style="color:{color};">{label}</span>'
        f'</div>'
    )


def style_chart(chart: alt.Chart) -> alt.Chart:
    return (
        chart.configure(
            background="transparent",
            font="Proxima Nova, Plus Jakarta Sans, sans-serif",
        )
        .configure_view(strokeWidth=0)
        .configure_axis(
            labelColor=TEXT_MUTED,
            titleColor=TEXT_MUTED,
            gridColor=LINE,
            domainColor=LINE,
            tickColor="transparent",
            labelFontSize=12,
        )
    )


df = load_complaints()

# --- SIDEBAR CONTROLS ---
with st.sidebar:
    st.markdown(
        f"""
        <div style="margin: 0.75rem 0 1.25rem 0;">
            <div style="font-size:0.7rem;font-weight:700;letter-spacing:0.12em;text-transform:uppercase;color:{ACCENT};">
                UX Research
            </div>
            <div style="font-size:1.25rem;font-weight:800;color:{TEXT};margin-top:0.15rem;">
                Spotify Monitor
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.button("Fetch & Label New Reviews", use_container_width=True):
        with st.spinner("Pulling latest Spotify reviews and labeling with Gemini AI..."):
            fetch_and_save_new_reviews()
        st.success("Updated! Refreshing view...")
        st.rerun()

    st.markdown(f"<div style='height:1px;background:{LINE};margin:1.35rem 0;'></div>", unsafe_allow_html=True)

    if not df.empty:
        search_query = st.text_input("Search reviews", placeholder="ads, playlist, crash...")

        all_issues = sorted(df["issue_type"].unique())
        selected_issues = st.multiselect("Issue Type", all_issues, default=all_issues)

        urgency_order = [u for u in ["High", "Medium", "Low"] if u in df["urgency"].unique()]
        selected_urgency = st.multiselect("Urgency", urgency_order, default=urgency_order)
    else:
        search_query = ""
        selected_issues = []
        selected_urgency = []

    st.markdown(
        f"""
        <div style="margin-top:2rem;padding-top:1rem;border-top:1px solid {LINE};font-size:0.76rem;color:{TEXT_MUTED};line-height:1.55;">
            AI Accuracy Eval: <strong style="color:{ACCENT};">6/6 (100%)</strong><br>
            Source: Google Play Store &middot; Free Stack
        </div>
        """,
        unsafe_allow_html=True,
    )

# --- HEADER ---
st.markdown(
    """
    <div class="top-header">
        <div>
            <div class="eyebrow">Spotify &middot; Google Play</div>
            <h1 class="main-title">Complaint Spotter</h1>
            <div class="main-sub">Automated UX feedback triage, urgency scoring &amp; spike monitoring</div>
        </div>
        <div class="status-line">
            <span class="status-dot"></span>
            Connected to reviews.db
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- EMPTY STATE ---
if df.empty:
    st.info("No complaints saved yet. Click **Fetch & Label New Reviews** in the sidebar to begin.")
    st.stop()

# Filter data
filtered_df = df[
    df["issue_type"].isin(selected_issues) & df["urgency"].isin(selected_urgency)
]
if search_query.strip():
    q = search_query.strip().lower()
    filtered_df = filtered_df[
        filtered_df["ux_summary"].str.lower().str.contains(q, na=False)
        | filtered_df["comment"].str.lower().str.contains(q, na=False)
        | filtered_df["screen_area"].str.lower().str.contains(q, na=False)
    ]

# --- EDITORIAL KPI STRIP ---
total_count = len(df)
high_count = int((df["urgency"] == "High").sum())
high_pct = round((high_count / total_count) * 100) if total_count else 0
top_issue = df["issue_type"].value_counts().index[0]
top_issue_pct = round((df["issue_type"].value_counts().iloc[0] / total_count) * 100)
days_tracked = df["review_date"].nunique()

st.markdown(
    f"""
    <div class="kpi-strip">
        <div class="kpi-item">
            <div class="kpi-label">Saved Complaints</div>
            <div class="kpi-num">{total_count}</div>
            <div class="kpi-note">1★ &amp; 2★ unique reviews</div>
        </div>
        <div class="kpi-item">
            <div class="kpi-label">High Urgency</div>
            <div class="kpi-num" style="color:{HIGH_COLOR};">{high_count}</div>
            <div class="kpi-note">{high_pct}% of tracked feedback</div>
        </div>
        <div class="kpi-item">
            <div class="kpi-label">Top Pain Point</div>
            <div class="kpi-num" style="font-size:1.55rem;color:{ACCENT};padding-top:0.2rem;">{html.escape(top_issue)}</div>
            <div class="kpi-note">{top_issue_pct}% of all complaints</div>
        </div>
        <div class="kpi-item">
            <div class="kpi-label">Days Tracked</div>
            <div class="kpi-num">{days_tracked}</div>
            <div class="kpi-note">Latest: {df['review_date'].max()}</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- SPIKE MONITOR ---
alerts = find_spike_alerts(df)
if alerts:
    for alert in alerts:
        st.markdown(
            f'<div class="monitor-box"><span class="monitor-dot" style="background:{HIGH_COLOR};"></span>'
            f'<div>{alert}</div></div>',
            unsafe_allow_html=True,
        )
elif days_tracked < 2:
    st.markdown(
        f'<div class="monitor-box"><span class="monitor-dot" style="background:{ACCENT};"></span>'
        f'<div><strong>Spike monitoring ready</strong> — current reviews are from 1 date. '
        f'Run a fetch on another day to detect day-over-day spikes.</div></div>',
        unsafe_allow_html=True,
    )
else:
    st.markdown(
        f'<div class="monitor-box"><span class="monitor-dot" style="background:{ACCENT};"></span>'
        f'<div>No unusual complaint spikes detected across tracked dates.</div></div>',
        unsafe_allow_html=True,
    )

# --- CHARTS ---
st.markdown(
    '<div class="section-head"><div class="section-title">Overview</div></div>',
    unsafe_allow_html=True,
)

chart_col1, chart_col2 = st.columns([3, 2], gap="large")

with chart_col1:
    st.markdown('<div class="chart-title">By Issue Type</div>', unsafe_allow_html=True)
    st.markdown('<div class="chart-sub">Most frequent friction points reported by users</div>', unsafe_allow_html=True)
    issue_df = filtered_df["issue_type"].value_counts().reset_index()
    issue_df.columns = ["Issue Type", "Count"]
    if not issue_df.empty:
        issue_chart = (
            alt.Chart(issue_df)
            .mark_bar(color=ACCENT, cornerRadiusEnd=4, height=24)
            .encode(
                x=alt.X("Count:Q", title=None, axis=alt.Axis(tickMinStep=1)),
                y=alt.Y("Issue Type:N", sort="-x", title=None),
                tooltip=["Issue Type", "Count"],
            )
            .properties(height=max(175, len(issue_df) * 44))
        )
        st.altair_chart(style_chart(issue_chart), use_container_width=True)
    else:
        st.caption("No reviews match your current filters.")

with chart_col2:
    st.markdown('<div class="chart-title">By Urgency</div>', unsafe_allow_html=True)
    st.markdown('<div class="chart-sub">Severity distribution of filtered feedback</div>', unsafe_allow_html=True)
    urg_df = (
        filtered_df["urgency"]
        .value_counts()
        .reindex(["High", "Medium", "Low"], fill_value=0)
        .reset_index()
    )
    urg_df.columns = ["Urgency", "Count"]
    urg_chart = (
        alt.Chart(urg_df)
        .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4, size=44)
        .encode(
            x=alt.X("Urgency:N", sort=["High", "Medium", "Low"], title=None, axis=alt.Axis(labelAngle=0)),
            y=alt.Y("Count:Q", title=None, axis=alt.Axis(tickMinStep=1)),
            color=alt.Color(
                "Urgency:N",
                scale=alt.Scale(
                    domain=["High", "Medium", "Low"],
                    range=[HIGH_COLOR, MED_COLOR, LOW_COLOR],
                ),
                legend=None,
            ),
            tooltip=["Urgency", "Count"],
        )
        .properties(height=max(175, len(issue_df) * 44 if not issue_df.empty else 175))
    )
    st.altair_chart(style_chart(urg_chart), use_container_width=True)

# --- SPOTIFY TRACKLIST-INSPIRED COMPLAINT FEED ---
st.markdown(
    f'<div class="section-head">'
    f'<div class="section-title">Feedback Log</div>'
    f'<div class="section-meta">{len(filtered_df)} of {total_count} shown</div>'
    f'</div>',
    unsafe_allow_html=True,
)

if filtered_df.empty:
    st.caption("No complaints match your search or filters.")
else:
    st.markdown(
        """
        <div class="track-header">
            <div>#</div>
            <div>UX Insight &amp; User Quote</div>
            <div>Category &amp; Area</div>
            <div>Urgency</div>
            <div style="text-align:right;">Rating</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    for idx, (_, row) in enumerate(filtered_df.iterrows(), start=1):
        stars = "★" * int(row["stars"]) + "☆" * (5 - int(row["stars"]))
        num = f"{idx:02d}"
        summary_safe = html.escape(str(row["ux_summary"]))
        comment_safe = html.escape(str(row["comment"]))
        issue_safe = html.escape(str(row["issue_type"]))
        area_safe = html.escape(str(row["screen_area"]))
        date_safe = html.escape(str(row["review_date"]))
        meter_html = signal_meter_html(str(row["urgency"]))

        st.markdown(
            f"""
            <div class="track-row">
                <div class="track-index">{num}</div>
                <div>
                    <div class="track-summary">{summary_safe}</div>
                    <div class="track-quote">“{comment_safe}”</div>
                </div>
                <div>
                    <div class="track-issue">{issue_safe}</div>
                    <div class="track-area">{area_safe}</div>
                </div>
                <div>{meter_html}</div>
                <div class="track-meta">
                    <div class="track-stars">{stars}</div>
                    <div>{date_safe}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
