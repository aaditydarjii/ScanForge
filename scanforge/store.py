import sqlite3
from datetime import datetime

from scanforge.analysis import TESTS

def connect():
    db = sqlite3.connect("scanforge.db")
    db.execute("CREATE TABLE IF NOT EXISTS runs (id INTEGER PRIMARY KEY, at TEXT, target TEXT, "
               "score INTEGER, high INTEGER, medium INTEGER, low INTEGER, info INTEGER)")
    db.execute("CREATE TABLE IF NOT EXISTS run_findings (run_id INTEGER, finding TEXT)")
    return db

def level(finding):
    if finding.startswith("[POSSIBLE"):
        return "High"
    if finding.startswith(("[WEAK", "[DIRECTORY", "[OPEN", "[CERTIFICATE")):
        return "Medium"
    return "Low" if finding.startswith("[MISSING]") else "Info"

def record(target, findings):
    score = 100 - sum(points for _, tag, points, _ in TESTS if any(f.startswith(tag) for f in findings))
    levels = [level(f) for f in findings]
    counts = [levels.count(name) for name in ("High", "Medium", "Low", "Info")]
    db = connect()
    cursor = db.execute("INSERT INTO runs (at, target, score, high, medium, low, info) VALUES (?, ?, ?, ?, ?, ?, ?)",
                        (datetime.now().strftime("%d %b %Y, %H:%M"), target, score, *counts))
    db.executemany("INSERT INTO run_findings VALUES (?, ?)", [(cursor.lastrowid, f) for f in findings])
    db.commit()
    db.close()

def runs():
    db = connect()
    result = []
    for row in db.execute("SELECT id, at, target, score, high, medium, low, info FROM runs ORDER BY id DESC").fetchall():
        item = dict(zip(["id", "at", "target", "score", "High", "Medium", "Low", "Info"], row))
        item["findings"] = [f for (f,) in db.execute("SELECT finding FROM run_findings WHERE run_id=?", (row[0],))]
        result.append(item)
    db.close()
    return result

def pages_db():
    db = connect()
    db.execute("CREATE TABLE IF NOT EXISTS run_pages (run_id INTEGER, page TEXT)")
    return db

def save_page(page):
    db = pages_db()
    db.execute("INSERT INTO run_pages SELECT max(id), ? FROM runs", (page,))
    db.commit()
    db.close()

def page_for(run_id):
    db = pages_db()
    row = db.execute("SELECT page FROM run_pages WHERE run_id=?", (run_id,)).fetchone()
    db.close()
    return row[0] if row else None
