import sqlite3
from pathlib import Path
from werkzeug.security import generate_password_hash
CATEGORIES=["Plumbing","Electrical","Appliance Repair","Carpentry","Painting","Cleaning","Other"]
SCHEMA="""
CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT NOT NULL,email TEXT NOT NULL UNIQUE,phone TEXT NOT NULL,password_hash TEXT NOT NULL,role TEXT NOT NULL CHECK(role IN ('user','provider','admin')),active INTEGER NOT NULL DEFAULT 1,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS categories(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT NOT NULL UNIQUE,active INTEGER NOT NULL DEFAULT 1);
CREATE TABLE IF NOT EXISTS providers(user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,business_name TEXT NOT NULL,service_area TEXT NOT NULL,bio TEXT DEFAULT '',availability TEXT NOT NULL DEFAULT 'Available',approved INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS provider_categories(provider_id INTEGER NOT NULL REFERENCES providers(user_id) ON DELETE CASCADE,category_id INTEGER NOT NULL REFERENCES categories(id),PRIMARY KEY(provider_id,category_id));
CREATE TABLE IF NOT EXISTS service_requests(id INTEGER PRIMARY KEY AUTOINCREMENT,user_id INTEGER NOT NULL REFERENCES users(id),provider_id INTEGER REFERENCES users(id),description TEXT NOT NULL,item_details TEXT DEFAULT '',service_area TEXT DEFAULT '',predicted_category TEXT NOT NULL,final_category TEXT NOT NULL,confidence REAL NOT NULL,status TEXT NOT NULL DEFAULT 'Submitted',provider_notes TEXT DEFAULT '',created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS feedback(id INTEGER PRIMARY KEY AUTOINCREMENT,request_id INTEGER NOT NULL UNIQUE REFERENCES service_requests(id) ON DELETE CASCADE,user_id INTEGER NOT NULL REFERENCES users(id),rating INTEGER NOT NULL CHECK(rating BETWEEN 1 AND 5),comment TEXT DEFAULT '',created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE INDEX IF NOT EXISTS idx_requests_user ON service_requests(user_id);
CREATE INDEX IF NOT EXISTS idx_requests_provider ON service_requests(provider_id);
CREATE INDEX IF NOT EXISTS idx_requests_status ON service_requests(status);
"""
def get_db(path):
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    db=sqlite3.connect(path,timeout=15)
    db.row_factory=sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    db.execute("PRAGMA busy_timeout=15000")
    return db
def init_db(path):
    db=get_db(path)
    db.executescript(SCHEMA)
    for name in CATEGORIES: db.execute("INSERT OR IGNORE INTO categories(name) VALUES(?)",(name,))
    db.commit(); db.close()
def create_user(path,name,email,phone,password,role):
    db=get_db(path)
    try:
        cur=db.execute("INSERT INTO users(name,email,phone,password_hash,role) VALUES(?,?,?,?,?)",(name,email.lower(),phone,generate_password_hash(password),role))
        db.commit(); return cur.lastrowid
    finally: db.close()
def categories(path,active=True):
    db=get_db(path); sql="SELECT name FROM categories"+(" WHERE active=1" if active else "")+" ORDER BY name"
    rows=[r[0] for r in db.execute(sql)]; db.close(); return rows
