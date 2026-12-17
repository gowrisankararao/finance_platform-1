import csv
from datetime import date
from decimal import Decimal

from sqlalchemy import select

from .database import Base, PROJECT_ROOT, SessionLocal, engine
from .models import Budget, Expense


def initialize_database() -> tuple[int, int]:
    Base.metadata.create_all(bind=engine)

    inserted_expenses = 0
    inserted_budgets = 0

    expenses_file = PROJECT_ROOT / "sample_data" / "expenses.csv"
    budgets_file = PROJECT_ROOT / "sample_data" / "budgets.csv"

    with SessionLocal() as session:
        with expenses_file.open(newline="", encoding="utf-8") as csv_file:
            for row in csv.DictReader(csv_file):
                exists = session.scalar(
                    select(Expense.transaction_id).where(
                        Expense.transaction_id == row["transaction_id"]
                    )
                )
                if exists:
                    continue

                session.add(
                    Expense(
                        transaction_id=row["transaction_id"],
                        date=date.fromisoformat(row["date"]),
                        department=row["department"],
                        category=row["category"],
                        description=row["description"],
                        amount=Decimal(row["amount"]),
                        currency=row["currency"],
                        status=row["status"],
                    )
                )
                inserted_expenses += 1

        with budgets_file.open(newline="", encoding="utf-8") as csv_file:
            for row in csv.DictReader(csv_file):
                month = date.fromisoformat(row["month"])
                exists = session.scalar(
                    select(Budget.budget_id).where(
                        Budget.month == month,
                        Budget.department == row["department"],
                    )
                )
                if exists:
                    continue

                session.add(
                    Budget(
                        month=month,
                        department=row["department"],
                        budget_amount=Decimal(row["budget_amount"]),
                        currency=row["currency"],
                    )
                )
                inserted_budgets += 1

        session.commit()

    return inserted_expenses, inserted_budgets


if __name__ == "__main__":
    expenses, budgets = initialize_database()
    print(
        "Database is ready. "
        f"Added {expenses} expense records and {budgets} budget records."
    )