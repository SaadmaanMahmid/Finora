from datetime import timedelta
from decimal import Decimal
from django.db.models import Count, Q, Sum
from django.shortcuts import render
from django.utils import timezone
from .models import Category, Expense


def dashboard(request):
    template_name = "dashboard/index.html"
    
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

    category_count = Category.objects.count()

    context = {
        "monthly_spending": expense_summary["monthly_spending"],
        "weekly_spending": expense_summary["weekly_spending"],
        "total_transactions": expense_summary["total_transactions"],
        "category_count": category_count,
    }

    return render(request, template_name, context)
