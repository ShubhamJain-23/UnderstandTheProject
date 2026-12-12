"""Unit tests for expense-cli."""

from pathlib import Path
from expenses.cli import add_expense, summarize_by_category


def test_add_and_summarize(tmp_path: Path) -> None:
    db = tmp_path / "expenses.json"
    add_expense(db, "Food", 12.5, "Lunch")
    add_expense(db, "food", 7.5, "Coffee")
    add_expense(db, "Books", 20.0, "Python")
    assert summarize_by_category(db) == {"books": 20.0, "food": 20.0}
