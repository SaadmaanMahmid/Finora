from decimal import Decimal
from django.conf import settings
from django.db import connection, IntegrityError, transaction
from django.db.models.deletion import ProtectedError
from django.test import TestCase
from django.utils import timezone
from .choices import PaymentMethod
from .models import Category, Expense

class ExpenseDatabaseTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()

        # Ensure tests are running against in-memory SQLite.
        database_name = str(connection.settings_dict["NAME"])

        if connection.vendor != "sqlite" or not (
            database_name == ":memory:"
            or (
                database_name.startswith("file:")
                and "mode=memory" in database_name
            )
        ):
            raise RuntimeError(
                "Integration tests require an in-memory SQLite database."
            )

        scripts_directory = settings.BASE_DIR / "database" / "scripts"

        schema_files = [
            "001_create_category.sql",
            "002_create_expense.sql",
        ]

        with connection.cursor() as cursor:
            for filename in schema_files:
                sql_file = scripts_directory / filename
                sql = sql_file.read_text(encoding="utf-8-sig")
                cursor.execute(sql)

        cls.category = Category.objects.create(
            name="Groceries",
            description="Household grocery expenses"
        )

    def create_expense(self):
        return Expense.objects.create(
            title="Weekly groceries",
            amount=Decimal("95.75"),
            expense_date=timezone.localdate(),
            payment_method=PaymentMethod.CREDIT_CARD,
            category=self.category,
            notes="Weekly shopping"
        )
    def test_create_and_retrieve_category(self):
        category = Category.objects.get(
            pk=self.category.pk
        )
        self.assertEqual(category.name, "Groceries")
        self.assertEqual(
            category.description,
            "Household grocery expenses"
        )

    def test_duplicate_category_is_rejected(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Category.objects.create(
                    name="Groceries"
                )

    def test_whitespace_category_is_rejected(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Category.objects.create(
                    name="   "
                )

    def test_create_and_retrieve_expense(self):
        expense = self.create_expense()
        saved_expense = Expense.objects.get(pk=expense.pk)
        self.assertEqual(
            saved_expense.title,
            "Weekly groceries"
        )
        self.assertEqual(
            saved_expense.amount,
            Decimal("95.75")
        )
        self.assertEqual(
            saved_expense.category_id,
            self.category.pk
        )

    def test_update_expense(self):
        expense = self.create_expense()
        expense.title = "Updated grocery expense"
        expense.amount = Decimal("135.65")
        expense.save()
        expense.refresh_from_db()
        self.assertEqual(
            expense.title,
            "Updated grocery expense"
        )
        self.assertEqual(
            expense.amount,
            Decimal("135.65")
        )

    def test_delete_expense(self):
        expense = self.create_expense()
        expense_id = expense.pk
        expense.delete()
        self.assertFalse(
            Expense.objects.filter(pk=expense_id).exists()
        )

    def test_invalid_category_reference_is_rejected(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Expense.objects.create(
                    title="Invalid expense",
                    amount=Decimal("25.00"),
                    expense_date=timezone.localdate(),
                    payment_method=PaymentMethod.CASH,
                    category_id=999999
                )

                connection.check_constraints()

    def test_referenced_category_cannot_be_deleted(self):
        self.create_expense()

        with self.assertRaises(ProtectedError):
            self.category.delete()

    def test_category_expense_relationship(self):
        expense = self.create_expense()
        category_expenses = self.category.expenses.all()
        self.assertEqual(category_expenses.count(), 1)
        self.assertEqual(category_expenses.first(), expense)

    def test_database_prevents_category_deletion(self):
        self.create_expense()
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute(
                        'DELETE FROM "CATEGORY" WHERE id = %s',
                        [self.category.pk]
                    )

    def test_invalid_expense_amount_is_rejected(self):
        invalid_amounts = [
            Decimal("0.00"),
            Decimal("-10.00")
        ]

        for amount in invalid_amounts:
            with self.subTest(amount=amount):
                with self.assertRaises(IntegrityError):
                    with transaction.atomic():
                        Expense.objects.create(
                            title="Invalid amount",
                            amount=amount,
                            expense_date=timezone.localdate(),
                            payment_method=PaymentMethod.CASH,
                            category=self.category
                        )

    def test_automatic_timestamps_are_populated(self):
        expense = self.create_expense()
        expense.refresh_from_db()
        self.assertIsNotNone(expense.created_at)
        self.assertIsNotNone(expense.updated_at)
        self.assertGreaterEqual(
            expense.updated_at,
            expense.created_at
        )