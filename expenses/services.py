from datetime import timedelta
from decimal import Decimal
from django.db.models import Count, Q, Sum
from django.utils import timezone
from .models import Category, Expense

def get_dashboard_summary():
    today = timezone.localdate()
    month_start = today.replace(day=1)
    week_start = today - timedelta(
        days=today.weekday()
    )

    expense_summary = Expense.objects.aggregate(
        monthly_spending=Sum(
            "amount",
            filter=Q(
                expense_date__range=(month_start, today)
            ),
            default=Decimal("0.00")
        ),

        weekly_spending=Sum(
            "amount",
            filter=Q(
                expense_date__range=(week_start, today)
            ),
            default=Decimal("0.00")
        ),

        total_transactions=Count("id")
    )

    expense_summary["category_count"] = (
        Category.objects.count()
    )

    return expense_summary


def get_category_spending():
    today = timezone.localdate()
    month_start = today.replace(day=1)

    category_spending = list(
        Expense.objects
        .filter(
            expense_date__range=(month_start, today)
        )
        .values("category_id", "category__name")
        .annotate(total=Sum("amount"))
        .order_by("-total", "category__name")
    )

    total_spending = sum(
        (category["total"] for category in category_spending),
        Decimal("0.00")
    )

    for category in category_spending:
        if total_spending > 0:
            category["percentage"] = round(
                category["total"] / total_spending * 100,
                1
            )
        else:
            category["percentage"] = Decimal("0.0")

    return category_spending


def get_recent_expenses(limit=50):
    return (
        Expense.objects
        .select_related("category")
        .order_by("-expense_date", "-id")[:limit]
    )