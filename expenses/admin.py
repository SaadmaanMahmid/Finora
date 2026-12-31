from django.contrib import admin
from .models import Category, Expense

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name",
        "description",
    )

    search_fields = (
        "name",
        "description",
    )

    ordering = ("name",)

    list_per_page = 20


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "title",
        "amount",
        "category",
        "expense_date",
        "payment_method",
    )

    list_filter = (
        "category",
        "payment_method",
        "expense_date",
    )

    search_fields = (
        "title",
        "notes",
        "category__name",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    list_select_related = ("category",)

    ordering = ("-expense_date", "-id")

    list_per_page = 20