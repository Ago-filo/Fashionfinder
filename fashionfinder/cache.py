"""Local TTL cache for public product metadata."""
import sqlite3
import json
import time
from contextlib import closing

class ProductCache:
    def __init__(self,path="products.db",ttl=3600):
        self.path,self.ttl=path,ttl
        with closing(sqlite3.connect(path)) as db,db:
            db.execute("CREATE TABLE IF NOT EXISTS cache(url TEXT PRIMARY KEY, payload TEXT, saved REAL)")
    def get(self,url):
        with closing(sqlite3.connect(self.path)) as db:
            row=db.execute("SELECT payload,saved FROM cache WHERE url=?",(url,)).fetchone()
        return json.loads(row[0]) if row and time.time()-row[1]<self.ttl else None
    def put(self,url,product):
        with closing(sqlite3.connect(self.path)) as db,db:
            db.execute("INSERT OR REPLACE INTO cache VALUES (?,?,?)",(url,json.dumps(product),time.time()))
    def clear(self):
        with closing(sqlite3.connect(self.path)) as db,db:
            db.execute("DELETE FROM cache")
