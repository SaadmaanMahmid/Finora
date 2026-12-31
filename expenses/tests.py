from datetime import timedelta
from decimal import Decimal
from django.core.exceptions import ValidationError
from django.test import SimpleTestCase
from django.utils import timezone
from .validators import (
    validate_not_whitespace,
    validate_expense_date,
)
from .choices import PaymentMethod
from .models import Category, Expense

class WhitespaceValidatorTests(SimpleTestCase):
    def test_valid_text_is_accepted(self):
        validate_not_whitespace("Entertainment")

    def test_empty_string_is_rejected(self):
        with self.assertRaises(ValidationError):
            validate_not_whitespace("")

    def test_spaces_only_are_rejected(self):
        with self.assertRaises(ValidationError):
            validate_not_whitespace("     ")

    def test_tabs_only_are_rejected(self):
        with self.assertRaises(ValidationError):
            validate_not_whitespace("\t\t")

    def test_newlines_only_are_rejected(self):
        with self.assertRaises(ValidationError):
            validate_not_whitespace("\n\n")

    def test_text_with_surrounding_spaces_is_accepted(self):
        validate_not_whitespace("  Transportation  ")

    def test_whitespace_error_code(self):
        with self.assertRaises(ValidationError) as context:
            validate_not_whitespace("   ")

        self.assertEqual(
            context.exception.code,
            "whitespace_only"
        )

class ExpenseDateValidatorTests(SimpleTestCase):
    def test_today_is_accepted(self):
        today = timezone.localdate()
        validate_expense_date(today)

    def test_past_date_is_accepted(self):
        yesterday = timezone.localdate() - timedelta(days=1)
        validate_expense_date(yesterday)

    def test_future_date_is_rejected(self):
        tomorrow = timezone.localdate() + timedelta(days=1)
        with self.assertRaises(ValidationError):
            validate_expense_date(tomorrow)

    def test_future_date_error_code(self):
        tomorrow = timezone.localdate() + timedelta(days=1)
        with self.assertRaises(ValidationError) as context:
            validate_expense_date(tomorrow)

        self.assertEqual(
            context.exception.code,
            "future_expense_date"
        )


class CategoryModelTests(SimpleTestCase):

    def test_valid_category_is_accepted(self):
        category = Category(
            name="Groceries",
            description="Weekly grocery expenses"
        )
        category.full_clean(validate_unique=False)

    def test_empty_category_name_is_rejected(self):
        category = Category(name="")
        with self.assertRaises(ValidationError) as context:
            category.full_clean(validate_unique=False)
        self.assertIn("name", context.exception.message_dict)

    def test_whitespace_category_name_is_rejected(self):
        category = Category(name="   ")
        with self.assertRaises(ValidationError) as context:
            category.full_clean(validate_unique=False)
        self.assertIn("name", context.exception.message_dict)

    def test_long_category_name_is_rejected(self):
        category = Category(name="A" * 251)
        with self.assertRaises(ValidationError) as context:
            category.full_clean(validate_unique=False)
        self.assertIn("name", context.exception.message_dict)

    def test_maximum_length_category_name_is_accepted(self):
        category = Category(name="A" * 240)
        category.full_clean(validate_unique=False)

    def test_optional_description_is_accepted(self):
        category = Category(name="Dining")
        category.full_clean(validate_unique=False)

class ExpenseModelTests(SimpleTestCase):

    def setUp(self):
        self.expense = Expense(
            title="Weekly groceries",
            amount=Decimal("85.50"),
            expense_date=timezone.localdate(),
            payment_method=PaymentMethod.CREDIT_CARD,
            category_id=1,
            notes="Weekly shopping"
        )

    def validate_expense(self):
        self.expense.full_clean(exclude=["category"])

    def test_valid_expense_is_accepted(self):
        self.validate_expense()

    def test_empty_title_is_rejected(self):
        self.expense.title = ""
        with self.assertRaises(ValidationError) as context:
            self.validate_expense()
        self.assertIn("title", context.exception.message_dict)

    def test_whitespace_title_is_rejected(self):
        self.expense.title = "   "
        with self.assertRaises(ValidationError) as context:
            self.validate_expense()
        self.assertIn("title", context.exception.message_dict)

    def test_zero_amount_is_rejected(self):
        self.expense.amount = Decimal("0.00")
        with self.assertRaises(ValidationError) as context:
            self.validate_expense()
        self.assertIn("amount", context.exception.message_dict)

    def test_negative_amount_is_rejected(self):
        self.expense.amount = Decimal("-25.75")
        with self.assertRaises(ValidationError) as context:
            self.validate_expense()
        self.assertIn("amount", context.exception.message_dict)

    def test_excess_decimal_places_are_rejected(self):
        self.expense.amount = Decimal("17.6666")
        with self.assertRaises(ValidationError) as context:
            self.validate_expense()
        self.assertIn("amount", context.exception.message_dict)

    def test_future_expense_date_is_rejected(self):
        self.expense.expense_date = (
            timezone.localdate() + timedelta(days=1)
        )
        with self.assertRaises(ValidationError) as context:
            self.validate_expense()
        self.assertIn(
            "expense_date",
            context.exception.message_dict
        )

    def test_invalid_payment_method_is_rejected(self):
        self.expense.payment_method = "BANK-DRAFT"
        with self.assertRaises(ValidationError) as context:
            self.validate_expense()
        self.assertIn(
            "payment_method",
            context.exception.message_dict
        )

    def test_optional_notes_are_accepted(self):
        self.expense.notes = None
        self.validate_expense()

    def test_maximum_amount_is_accepted(self):
        self.expense.amount = Decimal("9999999999999999.99")
        self.validate_expense()



    
