"""Command-line interface for expense-cli."""

from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path

from expenses.storage import load_expenses, save_expenses

DEFAULT_FILE = Path("expenses_data.json")


def add_expense(data_file: Path, category: str, amount: float, note: str) -> dict:
    if amount <= 0:
        raise ValueError("Amount must be positive.")
    records = load_expenses(data_file)
    entry = {"category": category.strip().lower(), "amount": round(amount, 2), "note": note.strip()}
    records.append(entry)
    save_expenses(data_file, records)
    return entry


def summarize_by_category(data_file: Path) -> dict[str, float]:
    totals: dict[str, float] = defaultdict(float)
    for item in load_expenses(data_file):
        totals[item["category"]] += float(item["amount"])
    return {cat: round(val, 2) for cat, val in sorted(totals.items())}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Track daily expenses in local JSON.")
    parser.add_argument("--file", type=Path, default=DEFAULT_FILE)
    sub = parser.add_subparsers(dest="command", required=True)

    add_p = sub.add_parser("add", help="Add an expense")
    add_p.add_argument("category")
    add_p.add_argument("amount", type=float)
    add_p.add_argument("--note", default="")

    sub.add_parser("summary", help="Show totals by category")
    args = parser.parse_args(argv)

    if args.command == "add":
        entry = add_expense(args.file, args.category, args.amount, args.note)
        print(f"Saved: {entry['category']} ${entry['amount']:.2f}")
    elif args.command == "summary":
        for cat, total in summarize_by_category(args.file).items():
            print(f"{cat}: ${total:.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
