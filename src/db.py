"""SQLite store for Ship Management AI (stdlib sqlite3, no ORM needed)."""
import os, sqlite3

DB_PATH = os.getenv("DATABASE_URL", "sqlite:///./data/ship.db").replace("sqlite:///", "")

def connect(path=None):
    p = path or DB_PATH
    os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
    conn = sqlite3.connect(p)
    conn.row_factory = sqlite3.Row
    return conn

def init_db(path=None):
    conn = connect(path)
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS vessels (id INTEGER PRIMARY KEY AUTOINCREMENT,
      name TEXT NOT NULL, type TEXT, capacity_teu INTEGER, status TEXT DEFAULT 'active');
    CREATE TABLE IF NOT EXISTS voyages (id INTEGER PRIMARY KEY AUTOINCREMENT,
      vessel_id INTEGER, origin TEXT, destination TEXT, distance_nm REAL, speed_kn REAL,
      weather TEXT DEFAULT 'calm', status TEXT DEFAULT 'planned');
    CREATE TABLE IF NOT EXISTS maintenance (id INTEGER PRIMARY KEY AUTOINCREMENT,
      vessel_id INTEGER, task TEXT, due_in_days INTEGER, priority TEXT DEFAULT 'medium');
    """)
    if conn.execute("SELECT COUNT(*) FROM vessels").fetchone()[0] == 0:
        conn.executemany("INSERT INTO vessels (name,type,capacity_teu) VALUES (?,?,?)",
            [("MV Padma Star", "Container", 1200), ("MV Meghna Queen", "Bulk Carrier", 800),
             ("MV Jamuna Express", "Tanker", 1500)])
        conn.executemany("INSERT INTO maintenance (vessel_id,task,due_in_days,priority) VALUES (?,?,?,?)",
            [(1, "Engine oil change", 12, "high"), (2, "Hull inspection", 30, "medium"),
             (3, "Lifeboat drill", 5, "high")])
    conn.commit(); conn.close()

def rows(conn, sql, params=()):
    return [dict(r) for r in conn.execute(sql, params).fetchall()]
