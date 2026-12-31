from django.core.exceptions import ValidationError
from django.utils import timezone

WHITESPACE_ERROR_MESSAGE = (
    "This field cannot contain only whitespace."
)
WHITESPACE_ERROR_CODE = "whitespace_only"

FUTURE_DATE_ERROR_MESSAGE = (
    "Expense date cannot be in the future."
)
FUTURE_DATE_ERROR_CODE = "future_expense_date"

def validate_not_whitespace(value):
    if not value.strip():
        raise ValidationError(WHITESPACE_ERROR_MESSAGE, code=WHITESPACE_ERROR_CODE)

def validate_expense_date(value):
    if value > timezone.localdate():
        raise ValidationError(FUTURE_DATE_ERROR_MESSAGE, code=FUTURE_DATE_ERROR_CODE)