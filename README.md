# RDRS: Ransomware Detection and Response System

A prototype that watches a folder for file changes, calculates file entropy to flag possible encryption, saves events to SQLite and shows them in a Streamlit dashboard.

## Features
- Logs created, modified, deleted and renamed files.
- Flags created or modified files with entropy of 7.0 or higher.
- Dashboard with filters, charts, automatic refresh and CSV export.

## How to run
1. Install the requirements:
   ```bash
   pip install -r requirements.txt
   ```
2. Start the monitor. It creates a `data` folder and watches it:
   ```bash
   python main.py
   ```
3. In a second terminal, start the dashboard:
   ```bash
   streamlit run dashboard.py
   ```
4. Add or edit a file inside `data` and watch the event appear.

Optional: `python seed_events.py` adds made-up sample events. Each run adds them again.

## Project structure
```text
app/database/db_manager.py   Database functions
app/database/rdrs.db         SQLite database
main.py                      Starts the monitor
file_monitor.py              Watches the folder
entropy_detector.py          Entropy calculation and threshold
dashboard.py                 Streamlit dashboard
seed_events.py               Sample data
requirements.txt             Dependencies
```

## Limitations
- Detects and warns only. It does not block or isolate anything.
- Compressed files such as ZIP and JPG can be flagged by mistake.
- Entropy is not checked for renamed files.
- <img width="1917" height="1025" alt="image" src="https://github.com/user-attachments/assets/a55ff7db-954f-413f-b910-99541ff67842" />

