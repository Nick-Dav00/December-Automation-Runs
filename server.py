#!/usr/bin/env python3
"""
December Automation Runs - Shared Backend Server
Lightweight REST API + SQLite database for multi-user collaboration.
Requires only standard Python 3 (no third-party pip dependencies required).
"""

import sys
import os
import json
import sqlite3
import argparse
from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from datetime import datetime

PORT = 8080
HOST = "0.0.0.0"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "runs.db")

# Default seed data for initial setup
DEFAULT_SEEDS = [
    {
        "id": "run-1733054400000",
        "startDate": "2026-12-01T08:30",
        "endDate": "2026-12-01T09:15",
        "system": "B59",
        "automationName": "BMC_RESET",
        "status": "PASSED",
        "loopCount": 5,
        "refCode": "",
        "jupiterTicket": "JUP-48190",
        "notes": "Executed 5 continuous warm reset cycles successfully."
    },
    {
        "id": "run-1733058000000",
        "startDate": "2026-12-01T09:45",
        "endDate": "2026-12-01T10:12",
        "system": "B502",
        "automationName": "OPEN_FRU",
        "status": "FAILED",
        "loopCount": 3,
        "refCode": "ERR_FRU_TIMEOUT_0x42",
        "jupiterTicket": "JUP-48215",
        "notes": "Failed on loop 3 during concurrent maintenance unlatch verification."
    },
    {
        "id": "run-1733061600000",
        "startDate": "2026-12-01T11:15",
        "endDate": "2026-12-01T12:45",
        "system": "B24",
        "automationName": "POWER_CYCLE",
        "status": "PASSED",
        "loopCount": 10,
        "refCode": "",
        "jupiterTicket": "",
        "notes": "10 full AC power cycles completed without voltage drops."
    },
    {
        "id": "run-1733065200000",
        "startDate": "2026-12-01T13:00",
        "endDate": "2026-12-01T13:20",
        "system": "B205",
        "automationName": "PCIE_LINK_TEST",
        "status": "FAILED",
        "loopCount": 1,
        "refCode": "RC_PCIE_DEGRADED_GEN3",
        "jupiterTicket": "JUP-48301",
        "notes": "Slot 2 PCIe link trained at Gen 3 x4 instead of Gen 4 x16."
    }
]

def init_db():
    os.makedirs(DATA_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS runs (
            id TEXT PRIMARY KEY,
            startDate TEXT NOT NULL,
            endDate TEXT,
            system TEXT NOT NULL,
            automationName TEXT NOT NULL,
            status TEXT NOT NULL,
            loopCount INTEGER NOT NULL DEFAULT 1,
            refCode TEXT,
            jupiterTicket TEXT,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()

    # Seed if empty
    cursor.execute("SELECT COUNT(*) FROM runs")
    count = cursor.fetchone()[0]
    if count == 0:
        for item in DEFAULT_SEEDS:
            cursor.execute("""
                INSERT INTO runs (id, startDate, endDate, system, automationName, status, loopCount, refCode, jupiterTicket, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                item["id"],
                item["startDate"],
                item.get("endDate", ""),
                item["system"],
                item["automationName"],
                item["status"],
                item.get("loopCount", 1),
                item.get("refCode", ""),
                item.get("jupiterTicket", ""),
                item.get("notes", "")
            ))
        conn.commit()
    conn.close()

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

class TrackerHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE_DIR, **kwargs)

    def _send_json(self, data, status_code=200):
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode("utf-8"))

    def _send_error(self, message, status_code=400):
        self._send_json({"error": message}, status_code)

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/runs":
            conn = get_db()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM runs ORDER BY startDate DESC")
            rows = cursor.fetchall()
            runs = []
            for r in rows:
                runs.append({
                    "id": r["id"],
                    "startDate": r["startDate"],
                    "endDate": r["endDate"] or "",
                    "system": r["system"],
                    "automationName": r["automationName"],
                    "status": r["status"],
                    "loopCount": r["loopCount"],
                    "refCode": r["refCode"] or "",
                    "jupiterTicket": r["jupiterTicket"] or "",
                    "notes": r["notes"] or ""
                })
            conn.close()
            self._send_json(runs)
            return

        if path == "/api/health":
            self._send_json({"status": "healthy", "timestamp": datetime.utcnow().isoformat()})
            return

        # Serve static files (HTML, JS, CSS)
        if path == "/":
            self.path = "/index.html"
        return super().do_GET()

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/runs":
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length)
            try:
                data = json.loads(body.decode("utf-8"))
            except Exception as e:
                self._send_error("Invalid JSON payload")
                return

            run_id = data.get("id") or f"run-{int(datetime.now().timestamp() * 1000)}"
            start_date = data.get("startDate") or datetime.now().isoformat()
            end_date = data.get("endDate", "")
            system = data.get("system", "B59")
            automation_name = data.get("automationName", "").strip()
            status = data.get("status", "PASSED")
            loop_count = int(data.get("loopCount", 1))
            ref_code = data.get("refCode", "").strip()
            jupiter_ticket = data.get("jupiterTicket", "").strip()
            notes = data.get("notes", "").strip()

            if not automation_name:
                self._send_error("Automation Name is required")
                return

            conn = get_db()
            cursor = conn.cursor()
            try:
                cursor.execute("""
                    INSERT INTO runs (id, startDate, endDate, system, automationName, status, loopCount, refCode, jupiterTicket, notes)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (run_id, start_date, end_date, system, automation_name, status, loop_count, ref_code, jupiter_ticket, notes))
                conn.commit()
            except Exception as e:
                conn.close()
                self._send_error(f"Database error: {str(e)}", 500)
                return

            conn.close()
            self._send_json({
                "id": run_id,
                "startDate": start_date,
                "endDate": end_date,
                "system": system,
                "automationName": automation_name,
                "status": status,
                "loopCount": loop_count,
                "refCode": ref_code,
                "jupiterTicket": jupiter_ticket,
                "notes": notes
            }, 201)
            return

        if path == "/api/runs/import":
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length)
            try:
                items = json.loads(body.decode("utf-8"))
                if not isinstance(items, list):
                    raise ValueError("Expected an array")
            except Exception:
                self._send_error("Invalid JSON array")
                return

            conn = get_db()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM runs")
            for item in items:
                cursor.execute("""
                    INSERT INTO runs (id, startDate, endDate, system, automationName, status, loopCount, refCode, jupiterTicket, notes)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    item.get("id") or f"run-{int(datetime.now().timestamp() * 1000)}",
                    item.get("startDate") or item.get("date", ""),
                    item.get("endDate", ""),
                    item.get("system", "B59"),
                    item.get("automationName", "Unknown"),
                    item.get("status", "PASSED"),
                    int(item.get("loopCount", 1)),
                    item.get("refCode", ""),
                    item.get("jupiterTicket", ""),
                    item.get("notes", "")
                ))
            conn.commit()
            conn.close()
            self._send_json({"imported": len(items)})
            return

        self._send_error("Not found", 404)

    def do_PUT(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path.startswith("/api/runs/"):
            run_id = path.split("/api/runs/")[1]
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length)
            try:
                data = json.loads(body.decode("utf-8"))
            except Exception:
                self._send_error("Invalid JSON payload")
                return

            conn = get_db()
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE runs
                SET startDate = ?, endDate = ?, system = ?, automationName = ?, status = ?, loopCount = ?, refCode = ?, jupiterTicket = ?, notes = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (
                data.get("startDate", ""),
                data.get("endDate", ""),
                data.get("system", "B59"),
                data.get("automationName", "").strip(),
                data.get("status", "PASSED"),
                int(data.get("loopCount", 1)),
                data.get("refCode", "").strip(),
                data.get("jupiterTicket", "").strip(),
                data.get("notes", "").strip(),
                run_id
            ))
            conn.commit()
            changes = conn.total_changes
            conn.close()

            if changes == 0:
                self._send_error("Run not found", 404)
                return

            self._send_json({"id": run_id, "updated": True})
            return

        self._send_error("Not found", 404)

    def do_DELETE(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/runs":
            # Delete all
            conn = get_db()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM runs")
            conn.commit()
            conn.close()
            self._send_json({"cleared": True})
            return

        if path.startswith("/api/runs/"):
            run_id = path.split("/api/runs/")[1]
            conn = get_db()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM runs WHERE id = ?", (run_id,))
            conn.commit()
            conn.close()
            self._send_json({"deleted": run_id})
            return

        self._send_error("Not found", 404)

def run_server(host=HOST, port=PORT):
    init_db()
    server_address = (host, port)
    httpd = HTTPServer(server_address, TrackerHandler)
    print(f"\n=======================================================")
    print(f"🚀 December Automation Run Tracker Server is running!")
    print(f"=======================================================")
    print(f"📡 Local URL:       http://localhost:{port}")
    print(f"🌐 Shared Network:  http://{host}:{port}")
    print(f"💾 Database:        {DB_PATH}")
    print(f"=======================================================\n")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping server...")
        httpd.server_close()
        sys.exit(0)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="December Automation Tracker Web Server")
    parser.add_argument("--host", default=HOST, help="Host address (default: 0.0.0.0)")
    parser.add_argument("--port", type=int, default=PORT, help="Port number (default: 8080)")
    args = parser.parse_args()
    run_server(args.host, args.port)
