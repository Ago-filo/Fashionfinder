"""Local SQLite favorites and search history."""
import sqlite3
import json
from contextlib import closing

class Storage:
    def __init__(self, path="fashionfinder.db"):
        self.path = path
        with closing(sqlite3.connect(path)) as db, db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS favorites(url TEXT PRIMARY KEY, title TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS history(id INTEGER PRIMARY KEY, preferences TEXT, queries TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP);
            """)
    def favorite(self, url, title):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("INSERT OR REPLACE INTO favorites VALUES (?,?)",(url,title))
    def remove(self,url):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("DELETE FROM favorites WHERE url=?",(url,))
    def favorites(self):
        with closing(sqlite3.connect(self.path)) as db:
            return db.execute("SELECT url,title FROM favorites ORDER BY title").fetchall()
    def record(self,preferences,queries):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("INSERT INTO history(preferences,queries) VALUES (?,?)",(preferences,json.dumps(queries,ensure_ascii=False)))
    def history(self):
        with closing(sqlite3.connect(self.path)) as db:
            return db.execute("SELECT preferences,queries,created FROM history ORDER BY id DESC LIMIT 100").fetchall()
