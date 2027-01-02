from decimal import Decimal
from django.urls import reverse
from django.utils import timezone
from .choices import PaymentMethod
from .models import Category, Expense
from .test_base import FinoraDatabaseTestCase


class DashboardViewTests(FinoraDatabaseTestCase):

    def setUp(self):
        super().setUp()

        self.dashboard_url = reverse(
            "expenses:dashboard"
        )

    def test_dashboard_returns_successful_response(self):
        response = self.client.get(self.dashboard_url)

        self.assertEqual(response.status_code, 200)

    def test_dashboard_uses_correct_template(self):
        response = self.client.get(self.dashboard_url)

        self.assertTemplateUsed(
            response,
            "dashboard/index.html"
        )

        self.assertTemplateUsed(
            response,
            "base.html"
        )

    def test_empty_dashboard_displays_welcome_banner(self):
        response = self.client.get(self.dashboard_url)

        self.assertContains(
            response,
            "Welcome to Finora"
        )

        self.assertContains(
            response,
            "No spending data yet"
        )

        self.assertContains(
            response,
            "No expenses recorded"
        )

        self.assertEqual(
            response.context["category_count"],
            0
        )

    def test_populated_dashboard_displays_expense(self):
        category = Category.objects.create(
            name="Groceries"
        )

        Expense.objects.create(
            title="Weekly grocery shopping",
            amount=Decimal("85.50"),
            expense_date=timezone.localdate(),
            payment_method=PaymentMethod.CREDIT_CARD,
            category=category
        )

        response = self.client.get(self.dashboard_url)

        self.assertEqual(response.status_code, 200)

        self.assertNotContains(
            response,
            "Welcome to Finora"
        )

        self.assertContains(
            response,
            "Weekly grocery shopping"
        )

        self.assertContains(
            response,
            "Groceries"
        )

        self.assertContains(
            response,
            "$85.50"
        )

        self.assertEqual(
            response.context["total_transactions"],
            1
        )

        self.assertEqual(
            response.context["category_count"],
            1
        )