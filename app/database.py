import os, sqlite3
from app.config import DB_PATH

def connect():
    os.makedirs(os.path.dirname(DB_PATH) or ".", exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with connect() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id TEXT PRIMARY KEY, customer_name TEXT, item TEXT,
            status TEXT, amount REAL, delivered_days_ago INTEGER
        );
        CREATE TABLE IF NOT EXISTS tickets (
            ticket_id TEXT PRIMARY KEY, status TEXT, note TEXT
        );
        CREATE TABLE IF NOT EXISTS conversations (
            conversation_id TEXT PRIMARY KEY, created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT, conversation_id TEXT,
            role TEXT, content TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT, conversation_id TEXT,
            rating INTEGER, comment TEXT
        );
        """)
        con.execute("INSERT OR IGNORE INTO orders VALUES (?,?,?,?,?,?)",
                    ("ORD-1001", "Demo Customer", "Wireless Headphones", "delivered", 2499.0, 5))
        con.execute("INSERT OR IGNORE INTO orders VALUES (?,?,?,?,?,?)",
                    ("ORD-1002", "Demo Customer", "Laptop Stand", "shipped", 1299.0, 0))
        con.execute("INSERT OR IGNORE INTO tickets VALUES (?,?,?)",
                    ("TKT-2001", "open", "Customer requested delivery update"))
