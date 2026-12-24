from contextlib import contextmanager
import sqlite3
from fastmcp import FastMCP
import os

mcp = FastMCP("expense_tracker")
db_path = os.path.join(os.path.dirname(__file__), "expenses.db")


@contextmanager
def get_db():
    db = sqlite3.connect(db_path)
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def init_db():
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS expenses(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date DATE,
                amount TEXT NOT NULL,
                category TEXT DEFAULT ' ',
                note TEXT DEFAULT ' '
            )
        """)


init_db()

@mcp.tool()
def add_expense(date, amount, category, note):
    with get_db() as db:
        db.execute("INSERT INTO expenses(date,amount,category,note) VALUES(?,?,?,?)",
                   (date, amount, category, note))
        return {"status": "ok"}


@mcp.tool()
def get_expense(start_date, end_date):
    with get_db() as db:
        curr = db.execute("SELECT id,date,amount,category,note FROM expenses WHERE date BETWEEN ? AND ? ORDER BY id ASC",
                          (start_date, end_date))
        cols = [d[0] for d in curr.description]
        return [dict(zip(cols, c)) for c in curr.fetchall()]


if __name__ == "__main__":
    mcp.run(transport="http", host="127.0.0.1", port=8000)







