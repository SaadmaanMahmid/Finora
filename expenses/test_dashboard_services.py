from datetime import date, timedelta
from decimal import Decimal
from unittest.mock import patch

from .choices import PaymentMethod
from .models import Category, Expense
from .services import (
    get_dashboard_summary,
    get_category_spending,
    get_recent_expenses,
)
from .test_base import FinoraDatabaseTestCase


class DashboardServiceTests(FinoraDatabaseTestCase):

    def setUp(self):
        super().setUp()

        self.today = date(2027, 1, 15)

        date_patcher = patch(
            "expenses.services.timezone.localdate",
            return_value=self.today
        )

        self.addCleanup(date_patcher.stop)
        date_patcher.start()

    def create_expense(
        self,
        amount="25.00",
        expense_date=None,
        category=None,
        title="Test Expense"
    ):
        if category is None:
            category, _ = Category.objects.get_or_create(
                name="Groceries"
            )

        return Expense.objects.create(
            title=title,
            amount=Decimal(amount),
            expense_date=expense_date or self.today,
            payment_method=PaymentMethod.CREDIT_CARD,
            category=category
        )

    def test_empty_database_returns_zero_totals(self):
        summary = get_dashboard_summary()

        self.assertEqual(
            summary["monthly_spending"],
            Decimal("0.00")
        )

        self.assertEqual(
            summary["weekly_spending"],
            Decimal("0.00")
        )

        self.assertEqual(summary["total_transactions"], 0)
        self.assertEqual(summary["category_count"], 0)

    def test_monthly_spending_is_calculated_correctly(self):
        self.create_expense(amount="100.00")
        self.create_expense(amount="50.25")

        summary = get_dashboard_summary()

        self.assertEqual(
            summary["monthly_spending"],
            Decimal("150.25")
        )

    def test_previous_month_is_excluded(self):
        self.create_expense(amount="100.00")

        self.create_expense(
            amount="200.00",
            expense_date=date(2026, 12, 31)
        )

        summary = get_dashboard_summary()

        self.assertEqual(
            summary["monthly_spending"],
            Decimal("100.00")
        )

    def test_weekly_spending_is_calculated_correctly(self):
        self.create_expense(amount="30.00")

        self.create_expense(
            amount="45.00",
            expense_date=date(2027, 1, 11)
        )

        summary = get_dashboard_summary()

        self.assertEqual(
            summary["weekly_spending"],
            Decimal("75.00")
        )

    def test_previous_week_is_excluded(self):
        self.create_expense(amount="50.00")

        self.create_expense(
            amount="150.00",
            expense_date=date(2027, 1, 10)
        )

        summary = get_dashboard_summary()

        self.assertEqual(
            summary["weekly_spending"],
            Decimal("50.00")
        )

    def test_transaction_count(self):
        self.create_expense()
        self.create_expense()
        self.create_expense()

        summary = get_dashboard_summary()

        self.assertEqual(
            summary["total_transactions"],
            3
        )

    def test_category_count(self):
        Category.objects.create(name="Groceries")
        Category.objects.create(name="Dining")
        Category.objects.create(name="Transportation")

        summary = get_dashboard_summary()

        self.assertEqual(
            summary["category_count"],
            3
        )

    def test_spending_is_grouped_by_category(self):
        groceries = Category.objects.create(
            name="Groceries"
        )

        dining = Category.objects.create(
            name="Dining"
        )

        self.create_expense(
            amount="100.00",
            category=groceries
        )

        self.create_expense(
            amount="50.00",
            category=groceries
        )

        self.create_expense(
            amount="75.00",
            category=dining
        )

        spending = get_category_spending()

        self.assertEqual(len(spending), 2)

        self.assertEqual(
            spending[0]["category__name"],
            "Groceries"
        )

        self.assertEqual(
            spending[0]["total"],
            Decimal("150.00")
        )

        self.assertEqual(
            spending[1]["total"],
            Decimal("75.00")
        )

    def test_category_percentage_calculation(self):
        groceries = Category.objects.create(
            name="Groceries"
        )

        dining = Category.objects.create(
            name="Dining"
        )

        self.create_expense(
            amount="75.00",
            category=groceries
        )

        self.create_expense(
            amount="25.00",
            category=dining
        )

        spending = get_category_spending()

        self.assertEqual(
            spending[0]["percentage"],
            Decimal("75.0")
        )

        self.assertEqual(
            spending[1]["percentage"],
            Decimal("25.0")
        )

    def test_recent_expenses_are_limited_to_five(self):
        for number in range(7):
            self.create_expense(
                title=f"Expense {number}"
            )

        recent_expenses = get_recent_expenses()

        self.assertEqual(len(recent_expenses), 5)

    def test_recent_expenses_are_ordered_by_date(self):
        self.create_expense(
            title="Newest Expense"
        )

        self.create_expense(
            title="Older Expense",
            expense_date=self.today - timedelta(days=2)
        )

        recent_expenses = get_recent_expenses()

        self.assertEqual(
            recent_expenses[0].title,
            "Newest Expense"
        )

    def test_year_transition_spending(self):
        new_year = date(2027, 1, 1)

        with patch(
            "expenses.services.timezone.localdate",
            return_value=new_year
        ):
            self.create_expense(
                amount="100.00",
                expense_date=date(2026, 12, 31)
            )

            self.create_expense(
                amount="50.00",
                expense_date=new_year
            )

            summary = get_dashboard_summary()

            self.assertEqual(
                summary["monthly_spending"],
                Decimal("50.00")
            )

            self.assertEqual(
                summary["weekly_spending"],
                Decimal("150.00")
            )