# 🛡️ RDRS — Ransomware Detection and Response System Dashboard

A real-time Streamlit security monitoring dashboard for **RDRS**, built to visualize file-monitoring events, entropy analysis, and suspicious encryption activity stored in SQLite.

## Features
- **Live SQLite Ingestion:** Reads `file_events` from `app/database/rdrs.db` with `@st.cache_data` caching and `@st.fragment(run_every="5s")` auto-refresh.
- **KPI & Triage Cards:** Tracks total events, monitored files, suspicious high-entropy events (`>= 7.0`), and created files.
- **Interactive Filtering & Charts:** Filter by event type or entropy threshold, inspect Plotly activity charts, review suspicious files, and export filtered CSV reports.
- **Cyber-Green SOC Theme:** Custom dark emerald styling with monospace typography (`JetBrains Mono`).

## Project Structure
```text
internship/
├── app/
│   └── database/
│       └── rdrs.db          # SQLite database (file_events table)
├── dashboard.py             # Main Streamlit application
├── requirements.txt         # Python dependencies
├── .gitignore
└── README.md