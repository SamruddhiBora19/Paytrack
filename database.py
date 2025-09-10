# database.py
import sqlite3
from datetime import datetime, date
from pathlib import Path
import calendar

# DB file next to this script
DB_PATH = Path(__file__).parent / "scheme_app.db"

def get_connection():
    """Return a sqlite3 connection; row_factory gives dict-like rows."""
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def _add_months(dt: date, months: int) -> date:
    """Add months correctly (handles month lengths and leap years)."""
    month = dt.month - 1 + months
    year = dt.year + month // 12
    month = month % 12 + 1
    day = min(dt.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)

def create_tables():
    """Create customers, schemes and payments tables. Returns True on success."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS customers (
        customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone TEXT,
        email TEXT,
        address TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS schemes (
        scheme_id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_id INTEGER NOT NULL,
        scheme_name TEXT,
        start_date TEXT,
        months INTEGER,
        total_amount REAL,
        end_date TEXT,
        FOREIGN KEY (customer_id) REFERENCES customers (customer_id)
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS payments (
        payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_id INTEGER NOT NULL,
        scheme_id INTEGER NOT NULL,
        payment_date TEXT,
        amount_paid REAL,
        notes TEXT,
        FOREIGN KEY (customer_id) REFERENCES customers (customer_id),
        FOREIGN KEY (scheme_id) REFERENCES schemes (scheme_id)
    )
    """)

    conn.commit()
    conn.close()
    return True

def add_customer(name, phone=None, email=None, address=None):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO customers (name, phone, email, address) VALUES (?, ?, ?, ?)",
        (name, phone, email, address),
    )
    conn.commit()
    last_id = cur.lastrowid
    conn.close()
    return last_id

def get_customers():
    """Return list of tuples (customer_id, name)."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT customer_id, name FROM customers ORDER BY customer_id")
    rows = cur.fetchall()
    conn.close()
    return [(r["customer_id"], r["name"]) for r in rows]

def add_scheme(customer_id, scheme_name, start_date, months, total_amount):
    """
    start_date can be a date object or ISO string 'YYYY-MM-DD'.
    Returns the new scheme_id.
    """
    if isinstance(start_date, str):
        start_dt = datetime.fromisoformat(start_date).date()
    elif isinstance(start_date, datetime):
        start_dt = start_date.date()
    elif isinstance(start_date, date):
        start_dt = start_date
    else:
        raise ValueError("start_date must be date or ISO string")

    end_dt = _add_months(start_dt, int(months))
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO schemes (customer_id, scheme_name, start_date, months, total_amount, end_date) VALUES (?, ?, ?, ?, ?, ?)",
        (customer_id, scheme_name, start_dt.isoformat(), int(months), float(total_amount), end_dt.isoformat())
    )
    conn.commit()
    last_id = cur.lastrowid
    conn.close()
    return last_id

def get_schemes_by_customer(customer_id):
    """Return list of tuples (scheme_id, scheme_name)."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT scheme_id, scheme_name FROM schemes WHERE customer_id = ? ORDER BY scheme_id", (customer_id,))
    rows = cur.fetchall()
    conn.close()
    return [(r["scheme_id"], r["scheme_name"]) for r in rows]

def add_payment(customer_id, scheme_id, payment_date, amount_paid, notes=None):
    """
    payment_date can be date or ISO string.
    Returns payment_id.
    """
    if isinstance(payment_date, (datetime, date)):
        pdate = payment_date.isoformat()
    else:
        pdate = str(payment_date)

    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO payments (customer_id, scheme_id, payment_date, amount_paid, notes) VALUES (?, ?, ?, ?, ?)",
        (customer_id, scheme_id, pdate, float(amount_paid), notes)
    )
    conn.commit()
    last_id = cur.lastrowid
    conn.close()
    return last_id

def get_payments():
    """Return joined payment rows as list of tuples."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
    SELECT p.payment_id, c.customer_id, c.name AS customer_name,
           s.scheme_id, s.scheme_name, p.payment_date, p.amount_paid, p.notes
    FROM payments p
    JOIN customers c ON p.customer_id = c.customer_id
    JOIN schemes s ON p.scheme_id = s.scheme_id
    ORDER BY p.payment_date, p.payment_id
    """)
    rows = cur.fetchall()
    conn.close()
    return [
        (r["customer_name"], r["scheme_name"], r["payment_date"], r["amount_paid"], r["notes"])
        for r in rows
    ]

# Optional: explicit export list (not required)
__all__ = [
    "get_connection", "create_tables", "add_customer", "get_customers",
    "add_scheme", "get_schemes_by_customer", "add_payment", "get_payments"
]
