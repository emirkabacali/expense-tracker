import sqlite3
from pathlib import Path
from src.models import Expense

DB_PATH = Path("data/expenses.db")


def get_connection():
    """Create and return a database connection."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def initialize_database():
    """Create the expenses table if it doesn't exist."""
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                amount      REAL    NOT NULL,
                category    TEXT    NOT NULL,
                description TEXT    NOT NULL,
                date        TEXT    NOT NULL
            )
        """)


def add_expense(expense: Expense) -> int:
    """Insert a new expense and return its id."""
    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO expenses (amount, category, description, date) VALUES (?, ?, ?, ?)",
            (expense.amount, expense.category, expense.description, expense.date),
        )
        return cursor.lastrowid


def get_all_expenses() -> list[Expense]:
    """Return all expenses ordered by date."""
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, amount, category, description, date FROM expenses ORDER BY date DESC"
        ).fetchall()
    return [Expense(id=r[0], amount=r[1], category=r[2], description=r[3], date=r[4]) for r in rows]


def delete_expense(expense_id: int) -> bool:
    """Delete an expense by id. Returns True if deleted."""
    with get_connection() as conn:
        cursor = conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        return cursor.rowcount > 0


def get_expenses_by_category(category: str) -> list[Expense]:
    """Return expenses filtered by category."""
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, amount, category, description, date FROM expenses WHERE category = ? ORDER BY date DESC",
            (category,),
        ).fetchall()
    return [Expense(id=r[0], amount=r[1], category=r[2], description=r[3], date=r[4]) for r in rows]


def get_summary() -> dict:
    """Return total spending grouped by category."""
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT category, SUM(amount) FROM expenses GROUP BY category"
        ).fetchall()
    return {row[0]: row[1] for row in rows}
def search_expenses(keyword: str) -> list[Expense]:
    """Search expenses by description keyword."""
    # Keyword'ü küçük harfe çeviriyoruz ki arama "Case Insensitive" (büyük-küçük harf duyarsız) olsun.
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, amount, category, description, date FROM expenses WHERE description LIKE ? ORDER BY date DESC",
            (f"%{keyword}%",),
        ).fetchall()
    return [Expense(id=r[0], amount=r[1], category=r[2], description=r[3], date=r[4]) for r in rows]