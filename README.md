# GRID / TRACK

Private developer productivity dashboard with a manual coding stopwatch, 25-minute focus countdown, rolling seven-day chart and local Git commit count.

## Run
Install Python 3.10+ with Tkinter. Git on PATH is required for optional repository metrics. Double-click `start-windows.bat` or run `python app.py`. Linux may require `python3-tk`.

Enter a project name and start coding or a focus session. Stop/save records elapsed time; completed focus sessions save automatically. Choose a repository to see commits across all local refs and all authors in the last seven calendar days. Export saved weekly sessions as CSV.

SQLite storage: `~/.grid-track/activity.sqlite3`. No analytics service, account, keystroke monitoring, automatic activity detection or network calls. Time is manually tracked, not measured from editor or application usage. A session is assigned to its starting day. Closing normally saves a running session; a crash can lose unsaved time. Git metric is repository activity, not a measure of your individual contributions.

## Tests
`python -m unittest -v`. Storage, duration and commit count tested. GUI launch tested under Linux/Xvfb; Windows and macOS are not yet verified.
