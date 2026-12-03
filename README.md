# Power Service Team Automation Tracker & Calendar

A multi-user web application and REST API to log, track, and analyze automation runs across target systems **B59**, **B502**, **B24**, and **B205** with a central **SQLite database**, real-time sync, dark/light theme, and a full **Test Activity Calendar**.

Created by Nicholas Davila

---

## 🧭 Pages & Views

1. **🏠 Dashboard (Home)** ([`index.html`](index.html)):
   - Log automation runs (Start/End times, loop count, system selector, failure refcode, Jupiter tickets, notes).
   - Real-time KPI summary cards and breakdown by system & workflow.
   - Run history table with search, filters (System, Pass/Fail, Tickets), and CSV/JSON export.
2. **📈 Test Activity Calendar** ([`calendar.html`](calendar.html)):
   - 12-Month full-year grid showing all test days.
   - Visual color coding:
     - 🟢 **Green**: 100% Passed
     - 🔴 **Red**: Failures Occurred
     - 🟡 **Amber**: Mixed (Passes and Failures)
   - Year switcher (◀ 2026 ▶) & System Filter (**B59**, **B502**, **B24**, **B205**).
   - Annual stats: Active Test Days, Total Runs, Pass/Fail totals, and Annual Success Rate.
   - **Day Run Inspector**: Click any highlighted day on the calendar to open a drawer listing all executions on that date.

---

## 🚀 Quick Start (Team Hosting)

From the `december_runs` directory, run:
```bash
./start.sh
```
Or directly:
```bash
python3 server.py --host 0.0.0.0 --port 8080
```

Then open:
- **Dashboard (Home)**: [http://localhost:8080](http://localhost:8080)
- **Test Activity Calendar**: [http://localhost:8080/calendar.html](http://localhost:8080/calendar.html)
- **For teammates on your network/VPN**: `http://<your-ip>:8080`
