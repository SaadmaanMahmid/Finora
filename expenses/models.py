from django.core.validators import MinValueValidator
from django.db import models
from decimal import Decimal

class Category(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=240, unique=True)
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
    title = models.CharField(max_length=200)
    amount = models.DecimalField(max_digits=18, decimal_places=2,
        validators=[
            MinValueValidator(Decimal("0.01"))
        ]
    )
    expense_date = models.DateField()
    payment_method = models.CharField(max_length=50)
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
