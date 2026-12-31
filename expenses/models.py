from django.core.validators import MinValueValidator
from django.db import models
from decimal import Decimal
from .choices import PaymentMethod
from .validators import (
    validate_not_whitespace,
    validate_expense_date
)

class Category(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=240, unique=True, validators=[validate_not_whitespace])
    description = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'CATEGORY'
        verbose_name_plural = 'Categories'
        ordering = ['name']

    def __str__ (self):
        return self.name

class Expense(models.Model):
    id = models.AutoField(primary_key=True)
    title = models.CharField(max_length=400, validators=[validate_not_whitespace])
    amount = models.DecimalField(max_digits=18, decimal_places=2,
        validators=[
            MinValueValidator(Decimal("0.01"))
        ]
    )
    expense_date = models.DateField(validators=[validate_expense_date])
    payment_method = models.CharField(max_length=50, choices=PaymentMethod.choices)
    notes = models.TextField(blank=True, null=True)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, db_column="category_id", related_name="expenses")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False
        db_table = 'EXPENSE'
        ordering = ["-expense_date", "-id"]
    
    def __str__ (self):
        return self.title
