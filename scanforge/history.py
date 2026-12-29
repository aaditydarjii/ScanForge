import json
import sqlite3

def compare(target, items):
    db = sqlite3.connect("scanforge.db")
    db.execute("CREATE TABLE IF NOT EXISTS scans (id INTEGER PRIMARY KEY, target TEXT, items TEXT)")
    row = db.execute("SELECT items FROM scans WHERE target=? ORDER BY id DESC LIMIT 1", (target,)).fetchone()
    db.execute("INSERT INTO scans (target, items) VALUES (?, ?)", (target, json.dumps(sorted(items))))
    db.commit()
    db.close()
    if row is None:
        return "First saved scan of this target"
    old, new = set(json.loads(row[0])), set(items)
    return f"Page issues since last scan: {len(old - new)} fixed, {len(new - old)} new, {len(old & new)} still open"
