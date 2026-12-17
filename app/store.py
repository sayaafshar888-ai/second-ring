"""SQLite store and the follow-up rules that need state: approve, wait, stop when the customer answers."""
import json, sqlite3, time
from contextlib import contextmanager
from . import engine

SCHEMA = """
CREATE TABLE IF NOT EXISTS leads(id INTEGER PRIMARY KEY, external_id TEXT UNIQUE, name TEXT NOT NULL, text TEXT NOT NULL,
  consent INTEGER NOT NULL, status TEXT NOT NULL, reading TEXT NOT NULL, created_at REAL NOT NULL);
CREATE TABLE IF NOT EXISTS messages(id INTEGER PRIMARY KEY, lead_id INTEGER NOT NULL REFERENCES leads(id), step INTEGER NOT NULL,
  text TEXT NOT NULL, status TEXT NOT NULL, due_at REAL NOT NULL, sent_at REAL, UNIQUE(lead_id, step));
CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY, lead_id INTEGER, at REAL NOT NULL, text TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY, value REAL NOT NULL);
"""

class NotFound(Exception): pass
class Conflict(Exception): pass
class Blocked(Exception):
    def __init__(self, reasons): super().__init__("; ".join(reasons)); self.reasons = reasons

class Store:
    def __init__(self, path, model, company="Northside Home Services", clock=time.time):
        self.path, self.model, self.company, self.clock = str(path), model, company, clock
        with self.db() as c: c.executescript(SCHEMA)

    @contextmanager
    def db(self):
        c = sqlite3.connect(self.path, timeout=10); c.row_factory = sqlite3.Row
        c.execute("PRAGMA foreign_keys=ON")
        try:
            with c: yield c
        finally: c.close()

    def now(self, c):
        r = c.execute("SELECT value FROM meta WHERE key='skip'").fetchone()
        return self.clock() + (r["value"] if r else 0)

    def log(self, c, lead_id, text): c.execute("INSERT INTO events(lead_id,at,text) VALUES(?,?,?)", (lead_id, self.now(c), text))

    def lead(self, c, lead_id):
        r = c.execute("SELECT * FROM leads WHERE id=?", (lead_id,)).fetchone()
        if not r: raise NotFound("No such enquiry")
        return r

    def add(self, name, text, consent=True, external_id=None):
        """A form that is sent twice with the same external_id makes one enquiry, not two."""
        with self.db() as c:
            c.execute("BEGIN IMMEDIATE")
            if external_id:
                old = c.execute("SELECT id FROM leads WHERE external_id=?", (external_id,)).fetchone()
                if old: return old["id"], False
            read = engine.classify(text, self.model); now = self.now(c)
            first = engine.draft(read["intent"], 0, name, read["trade"], self.company)
            status = "open" if first else "filtered"
            lead_id = c.execute("INSERT INTO leads(external_id,name,text,consent,status,reading,created_at) VALUES(?,?,?,?,?,?,?)",
                (external_id, name, text, int(consent), status, json.dumps(read), now)).lastrowid
            self.log(c, lead_id, f"Read as {read['intent'].replace('_', ' ')}")
            if first:
                c.execute("INSERT INTO messages(lead_id,step,text,status,due_at) VALUES(?,0,?,'draft',?)", (lead_id, first, now))
            return lead_id, True

    def approve(self, lead_id, text=None):
        with self.db() as c:
            c.execute("BEGIN IMMEDIATE"); self.wake(c)
            lead = self.lead(c, lead_id)
            m = c.execute("SELECT * FROM messages WHERE lead_id=? AND status='draft' ORDER BY step", (lead_id,)).fetchone()
            if not m or lead["status"] != "open": raise Conflict("Nothing is waiting for approval")
            text = m["text"] if text is None else text
            bad = engine.problems(text)
            if bad: raise Blocked(bad)
            now, read = self.now(c), json.loads(lead["reading"])
            c.execute("UPDATE messages SET status='sent', text=?, sent_at=? WHERE id=?", (text, now, m["id"]))
            self.log(c, lead_id, "Message approved by a person" + (" after an edit" if text != m["text"] else ""))
            delays, step = engine.DELAYS[read["intent"]], m["step"]
            if not lead["consent"]: self.log(c, lead_id, "No follow-ups: the customer did not agree to them")
            elif step < len(delays):
                nxt = engine.draft(read["intent"], step + 1, lead["name"], read["trade"], self.company)
                c.execute("INSERT INTO messages(lead_id,step,text,status,due_at) VALUES(?,?,?,'waiting',?)", (lead_id, step + 1, nxt, now + delays[step]))
            else:
                c.execute("UPDATE leads SET status='no_answer' WHERE id=?", (lead_id,)); self.log(c, lead_id, "All follow-ups sent")

    def stop(self, lead_id, status, why):
        """The customer replied or booked: nothing more goes out."""
        with self.db() as c:
            c.execute("BEGIN IMMEDIATE"); lead = self.lead(c, lead_id)
            if lead["status"] == "filtered": raise Conflict("This is not a customer enquiry")
            n = c.execute("UPDATE messages SET status='cancelled' WHERE lead_id=? AND status IN('draft','waiting')", (lead_id,)).rowcount
            c.execute("UPDATE leads SET status=? WHERE id=?", (status, lead_id)); self.log(c, lead_id, why + (", follow-up stopped" if n else ""))

    def wake(self, c):
        """Follow-ups that are due become drafts. They still wait for a person."""
        for m in c.execute("SELECT id,lead_id FROM messages WHERE status='waiting' AND due_at<=?", (self.now(c),)).fetchall():
            c.execute("UPDATE messages SET status='draft' WHERE id=?", (m["id"],)); self.log(c, m["lead_id"], "Follow-up is ready for approval")

    def skip(self, seconds):
        """Demo only: move the clock forward."""
        with self.db() as c:
            c.execute("INSERT INTO meta VALUES('skip',?) ON CONFLICT(key) DO UPDATE SET value=value+excluded.value", (seconds,)); self.wake(c)

    def state(self):
        with self.db() as c:
            self.wake(c)
            msgs = {}
            for m in c.execute("SELECT * FROM messages ORDER BY step"): msgs.setdefault(m["lead_id"], []).append(dict(m))
            leads = [dict(r) | dict(reading=json.loads(r["reading"]), consent=bool(r["consent"]), messages=msgs.get(r["id"], []))
                     for r in c.execute("SELECT * FROM leads ORDER BY id DESC LIMIT 200")]
            events = [dict(r) for r in c.execute("SELECT * FROM events ORDER BY id DESC LIMIT 60")]
            return dict(now=self.now(c), company=self.company, leads=leads, events=events)
