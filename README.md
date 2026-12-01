# December Automation Run Tracker (Shared Team Web App)

A multi-user web application and REST API to log, track, and analyze December 2026 automation runs, start/end timestamps, loop counts, failure refcodes, and Jupiter ticket numbers across target systems **B59**, **B502**, **B24**, and **B205** with a central **SQLite database**.

---

## 🚀 Quick Start (Team Hosting)

### Method 1: Run directly with Python (No installation needed)
From the `december_runs` directory, run:
```bash
./start.sh
```
Or directly:
```bash
python3 server.py --host 0.0.0.0 --port 8080
```
Then open:
- **On your machine**: [http://localhost:8080](http://localhost:8080)
- **For your teammates on the network/VPN**: `http://<your-ip-or-hostname>:8080`

---

### Method 2: Run with Docker / Podman
To build and run in a container:
```bash
# Build container image
docker build -t december-runs december_runs/

# Run container with persistent database volume
docker run -d -p 8080:8080 -v $(pwd)/december_runs/data:/app/data --name december-tracker december-runs
```

---

## 🛠️ Features Included

1. **Shared Multi-User Database**:
   - Central SQLite database (`december_runs/data/runs.db`).
   - Every teammate's runs, updates, and deletes are saved centrally.
   - **Real-Time Live Sync**: The dashboard automatically syncs and refreshes whenever any teammate logs a run.
   - **Offline Fallback**: If the server is unreachable, it automatically falls back to browser `localStorage`.

2. **System Selection Tabs**:
   - Quick-pick tabs for **B59**, **B502**, **B24**, and **B205** (plus custom "Other" option).
   - System-specific color-coded badges and system filter dropdown.

3. **Automation Run Logging**:
   - Automation Name / ID (with autocomplete suggestions)
   - Status (Passed / Failed with active visual toggles)
   - **Start & End Time** with 1-click **"Set Now"** helpers and automatic duration calculations (`⏱️ 45m`, `⏱️ 1h 15m`).
   - Loop Iteration counter
   - Failure Ref Code (e.g. `ERR_FRU_TIMEOUT_0x42`, `RC_PCIE_DEGRADED`)
   - Jupiter Defect Ticket numbers (e.g. `JUP-48190`, `JUP-48215`) with 1-click copy
   - Notes & Observations

4. **Analytics & Breakdowns**:
   - **Runs by System**: Pass/fail rates and loop cycles for B59, B502, B24, B205.
   - **Runs by Automation**: Pass rates and total executions per workflow.
   - **Jupiter Tickets & Failures Watchlist**.

5. **Data Management & Export**:
   - **Export CSV** (includes Start Time, End Time, Duration, System, Tickets, Refcodes, Notes).
   - **Export JSON & Import JSON** for central database backup and restore.

---

## 📡 REST API Endpoints

- `GET  /api/runs` — Fetch all runs
- `POST /api/runs` — Create a new run
- `PUT  /api/runs/:id` — Update an existing run
- `DELETE /api/runs/:id` — Delete a run
- `POST /api/runs/import` — Bulk import runs into SQLite
- `GET  /api/health` — Health check status
