# GRID / TRACK v0.3

Private, Nothing-inspired productivity dashboard. Python 3.10+ with Tkinter. Run python app.py or double-click start-windows.bat. Git on PATH for optional commit metrics.

## New
- Optional Windows foreground app time sampling every 5 seconds. Explicit opt-in each launch; disabled by default. Records executable basenames and approximate daily totals locally, not titles, URLs, file paths, keystrokes or screenshots. Skips idle periods (60-second threshold), interrupted sampling gaps, app transitions and manual sessions. Sampling estimates time, not exact active coding time; all applications may be counted. Protected processes may be unavailable.
- Separate today and rolling 7-day manual/focus/app time; animated stacked daily chart.
- Clear automatic app history independently of manual sessions; export weekly CSV.
- Existing manual coding timer, 25-minute focus countdown, Git commit metric and SQLite storage retained.

Automatic tracking is Windows-only, only runs while the app is open, and is not installed as a background service. Native Windows sensor behavior is unverified; Linux/macOS support manual timers and analytics. No network requests. Local database at ~/.grid-track/activity.sqlite3. Clear app history removes app records from the active database, not from prior exports or backups. The sampling interval is approximate; sleep/long gaps are discarded. Manual sessions are assigned to their starting day; focus is included in manual time, not added again. Git counts all refs/all authors.

## Tests
python -m unittest -v. New tests cover sampler timing, idle/disabled behavior, totals and CSV escaping. Windows foreground API has not been tested on a native Windows system.

## v0.3 — Focus analytics
- Set focus duration from 1 to 240 minutes (default 25), and a daily manual coding/focus goal from 1 to 1440 minutes (default 120).
- Daily goal progress and current consecutive active days (bounded by the rolling seven-day data window). App usage never contributes to coding goals.
- Seven-day project report: manual time, focus time (included in manual time), session count, ranked by time.
- Goal and duration inputs reset at restart; sessions remain in local SQLite. Existing Windows-only opt-in sampling, CSV and animated chart remain unchanged.

Run `python -m unittest -v` to include the new workspace tests. Native OS limitations from v0.2 still apply.
