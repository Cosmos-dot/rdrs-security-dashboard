import sqlite3
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

from entropy_detector import ENTROPY_THRESHOLD

# Dashboard configuration
st.set_page_config(
    page_title="RDRS Security Dashboard",
    page_icon="🛡️",
    layout="wide",
)

# Cyber Terminal / Matrix Green SOC Theme
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@500;700&display=swap');

/* App background with subtle emerald radial glow */
.stApp {
    background: radial-gradient(circle at top right, #082419 0%, #050d0a 48%, #030705 100%);
    color: #bbf7d0;
    font-family: 'Inter', sans-serif;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: rgba(4, 13, 9, 0.94);
    border-right: 1px solid rgba(34, 197, 94, 0.25);
    backdrop-filter: blur(12px);
}

section[data-testid="stSidebar"] * {
    color: #86efac;
}

/* Headings */
h1 {
    font-family: 'JetBrains Mono', monospace !important;
    font-weight: 700 !important;
    letter-spacing: -0.02em;
    background: linear-gradient(90deg, #4ade80, #10b981);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

h2, h3 {
    color: #4ade80 !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-weight: 600 !important;
    letter-spacing: -0.01em;
}

p, span, label, .stCaption {
    color: #86efac;
}

/* Glass metric cards with neon green top accent */
div[data-testid="stMetric"] {
    background: rgba(6, 22, 15, 0.78);
    border: 1px solid rgba(34, 197, 94, 0.24);
    border-top: 3px solid #22c55e;
    padding: 20px 22px;
    border-radius: 14px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.45);
    backdrop-filter: blur(10px);
    transition: transform 0.2s ease, border-color 0.2s ease;
}

div[data-testid="stMetric"]:hover {
    transform: translateY(-2px);
    border-color: rgba(74, 222, 128, 0.65);
}

div[data-testid="stMetricLabel"] {
    color: #4ade80 !important;
    font-size: 0.85rem;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    font-weight: 600;
}

div[data-testid="stMetricValue"] {
    color: #dcfce7 !important;
    font-family: 'JetBrains Mono', monospace;
    font-size: 2rem;
    font-weight: 700;
    text-shadow: 0 0 12px rgba(34, 197, 94, 0.35);
}

/* Primary buttons */
.stButton > button,
.stDownloadButton > button {
    background: linear-gradient(135deg, #16a34a, #059669);
    color: #ecfdf5;
    border: 1px solid rgba(74, 222, 128, 0.45);
    border-radius: 10px;
    padding: 10px 20px;
    font-family: 'JetBrains Mono', monospace;
    font-weight: 600;
    letter-spacing: 0.02em;
    box-shadow: 0 4px 14px rgba(22, 163, 74, 0.35);
    transition: all 0.2s ease;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    transform: translateY(-1px);
    box-shadow: 0 6px 20px rgba(74, 222, 128, 0.45);
    color: #ffffff;
}

/* Tables & charts */
div[data-testid="stDataFrame"] {
    background: rgba(6, 22, 15, 0.72);
    border: 1px solid rgba(34, 197, 94, 0.24);
    border-radius: 14px;
    overflow: hidden;
}

div[data-testid="stPlotlyChart"] {
    background: rgba(6, 22, 15, 0.78);
    border: 1px solid rgba(34, 197, 94, 0.24);
    border-radius: 14px;
    padding: 12px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.38);
}

/* Alerts & dividers */
div[data-testid="stAlert"] {
    border-radius: 12px;
    border: 1px solid rgba(74, 222, 128, 0.3);
}

hr {
    border: none;
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(74, 222, 128, 0.45), transparent);
}
</style>
""",
    unsafe_allow_html=True,
)

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "app" / "database" / "rdrs.db"


@st.cache_data(ttl=3)
def load_events(db_path_str: str) -> pd.DataFrame:
    db_path = Path(db_path_str)
    if not db_path.exists():
        return pd.DataFrame()

    try:
        with sqlite3.connect(db_path) as connection:
            return pd.read_sql_query(
                "SELECT * FROM file_events ORDER BY id DESC",
                connection,
            )
    except sqlite3.Error:
        return pd.DataFrame()


@st.fragment(run_every="5s")
def render_dashboard():
    st.title("🛡️ RDRS - Ransomware Detection and Response System")
    st.caption("File Monitoring | Entropy Analysis | Security Event History")

    df = load_events(str(DB_PATH))

    # Sidebar controls
    st.sidebar.title("RDRS Controls")
    st.sidebar.write("Database:", str(DB_PATH))
    st.sidebar.write("Database available:", DB_PATH.exists())

    if st.sidebar.button("Refresh Dashboard"):
        st.cache_data.clear()
        st.rerun()

    if df.empty:
        st.warning("No security events found. Start the RDRS monitoring system or seed sample events.")
        st.stop()

    # Optional filters
    event_types = sorted(df["event_type"].dropna().unique().tolist()) if "event_type" in df.columns else []
    selected_types = st.sidebar.multiselect(
        "Event Types",
        options=event_types,
        default=event_types,
    )
    only_suspicious = st.sidebar.checkbox(f"Only high entropy (>= {ENTROPY_THRESHOLD})", value=False)

    filtered = df.copy()
    if event_types and selected_types:
        filtered = filtered[filtered["event_type"].isin(selected_types)]

    if "entropy" in filtered.columns:
        filtered["entropy"] = pd.to_numeric(filtered["entropy"], errors="coerce")
        if only_suspicious:
            filtered = filtered[filtered["entropy"] >= ENTROPY_THRESHOLD]

    # Metrics
    total_events = len(filtered)
    suspicious_events = (
        (filtered["entropy"] >= ENTROPY_THRESHOLD).sum()
        if "entropy" in filtered.columns
        else 0
    )
    unique_files = filtered["file_name"].nunique() if "file_name" in filtered.columns else 0
    created_events = (
        (filtered["event_type"] == "CREATED").sum()
        if "event_type" in filtered.columns
        else 0
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Events", total_events)
    c2.metric("Monitored Files", unique_files)
    c3.metric("Suspicious Events", int(suspicious_events))
    c4.metric("Files Created", int(created_events))

    st.divider()

    # Event chart
    st.subheader("📊 File Activity")
    if "event_type" in filtered.columns and not filtered.empty:
        event_counts = (
            filtered["event_type"]
            .value_counts()
            .rename_axis("Event")
            .reset_index(name="Count")
        )
        fig = px.bar(
            event_counts,
            x="Event",
            y="Count",
            title="Security Events by Type",
        )
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="JetBrains Mono, monospace", color="#86efac"),
            margin=dict(l=20, r=20, t=50, b=20),
        )
        fig.update_traces(marker_color="#22c55e")
        st.plotly_chart(fig, use_container_width=True)

    # Entropy analysis
    st.subheader("🔍 File Entropy Analysis")
    if "entropy" in filtered.columns:
        entropy_cols = [c for c in ["file_name", "entropy", "event_type"] if c in filtered.columns]
        st.dataframe(filtered[entropy_cols].head(20), use_container_width=True)

    # Suspicious files
    st.subheader("🚨 Suspicious File Events")
    if "entropy" in filtered.columns:
        suspicious = filtered[filtered["entropy"] >= ENTROPY_THRESHOLD]
        if suspicious.empty:
            st.success("No suspicious high-entropy events found.")
        else:
            st.warning(f"{len(suspicious)} high-entropy events detected.")
            st.dataframe(suspicious, use_container_width=True)

    # Event history + CSV export
    st.subheader("📁 Recent Security Event History")
    st.dataframe(filtered.head(50), use_container_width=True)

    st.download_button(
        "Export Filtered CSV",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name="rdrs_security_events.csv",
        mime="text/csv",
    )

    st.caption(f"RDRS Dashboard | Entropy threshold: {ENTROPY_THRESHOLD}")


render_dashboard()