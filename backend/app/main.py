"""Finance Intelligence Platform API backed by PostgreSQL."""

from __future__ import annotations
from sqlalchemy import text

from datetime import date
from typing import Any

from fastapi import Depends, FastAPI, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .database import SessionLocal
from .models import Budget, Expense

app = FastAPI(
    title="Finance Intelligence Platform API",
    description="A learning project for expense insights and finance analytics.",
    version="0.2.0",
)


def get_db():
    """Provide one database session per request and always close it."""
    with SessionLocal() as session:
        yield session


def expense_to_dict(expense: Expense) -> dict[str, Any]:
    return {
        "transaction_id": expense.transaction_id,
        "date": expense.date.isoformat(),
        "department": expense.department,
        "category": expense.category,
        "description": expense.description,
        "amount": float(expense.amount),
        "currency": expense.currency,
        "status": expense.status,
    }


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/v1/expenses", tags=["expenses"])
def list_expenses(
    department: str | None = Query(default=None, description="Filter by department"),
    month: str | None = Query(
        default=None,
        pattern=r"^\d{4}-\d{2}$",
        description="Filter by YYYY-MM",
    ),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    statement = select(Expense)
    if department:
        statement = statement.where(func.lower(Expense.department) == department.lower())
    if month:
        year, month_number = (int(part) for part in month.split("-"))
        first_day = date(year, month_number, 1)
        if month_number == 12:
            next_month = date(year + 1, 1, 1)
        else:
            next_month = date(year, month_number + 1, 1)
        statement = statement.where(Expense.date >= first_day, Expense.date < next_month)

    rows = db.scalars(
        statement.order_by(Expense.date.desc(), Expense.transaction_id)
    ).all()
    return {"count": len(rows), "items": [expense_to_dict(row) for row in rows]}


@app.get("/api/v1/summary", tags=["insights"])
def expense_summary(db: Session = Depends(get_db)) -> dict[str, Any]:
    total_count, total_amount = db.execute(
        select(func.count(Expense.transaction_id), func.coalesce(func.sum(Expense.amount), 0))
    ).one()
    department_rows = db.execute(
        select(Expense.department, func.sum(Expense.amount))
        .group_by(Expense.department)
        .order_by(Expense.department)
    ).all()
    category_rows = db.execute(
        select(Expense.category, func.sum(Expense.amount))
        .group_by(Expense.category)
        .order_by(Expense.category)
    ).all()

    return {
        "currency": "USD",
        "transaction_count": total_count,
        "total_spend": round(float(total_amount), 2),
        "by_department": {name: round(float(amount), 2) for name, amount in department_rows},
        "by_category": {name: round(float(amount), 2) for name, amount in category_rows},
        "data_note": "Demonstration data only; amounts are fictional.",
    }
@app.get("/api/v1/budgets", tags=["budgets"])
def budget_summary(
    month: str = Query(
        ...,
        pattern=r"^\d{4}-(0[1-9]|1[0-2])$",
        description="Month to report, in YYYY-MM format",
    ),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    year, month_number = (int(part) for part in month.split("-"))
    first_day = date(year, month_number, 1)

    if month_number == 12:
        next_month = date(year + 1, 1, 1)
    else:
        next_month = date(year, month_number + 1, 1)

    actual_rows = db.execute(
        select(Expense.department, func.sum(Expense.amount))
        .where(Expense.date >= first_day, Expense.date < next_month)
        .group_by(Expense.department)
    ).all()
    actual_by_department = {
        department: float(amount) for department, amount in actual_rows
    }

    budgets = db.scalars(
        select(Budget)
        .where(Budget.month == first_day)
        .order_by(Budget.department)
    ).all()

    departments = []
    for budget in budgets:
        actual = round(actual_by_department.get(budget.department, 0.0), 2)
        planned = round(float(budget.budget_amount), 2)
        variance = round(actual - planned, 2)

        departments.append(
            {
                "department": budget.department,
                "budget": planned,
                "actual": actual,
                "variance": variance,
                "utilization_pct": round(actual / planned * 100, 1) if planned else 0,
                "status": "over budget" if variance > 0 else "within budget",
                "currency": budget.currency,
            }
        )

    return {
        "month": month,
        "departments": departments,
        "data_note": "Demonstration data only; budgets and amounts are fictional.",
    }
@app.get("/api/v1/reports/monthly-spending", tags=["reports"])
def monthly_spending_report(
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    rows = db.execute(
        text("""
            SELECT month, currency, total_spending
            FROM analytics.monthly_spending
            ORDER BY month, currency
        """)
    ).mappings().all()

    return {
        "count": len(rows),
        "items": [
            {
                "month": row["month"],
                "currency": row["currency"],
                "total_spending": float(row["total_spending"]),
            }
            for row in rows
        ],
    }