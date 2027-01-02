from django.shortcuts import render

from .services import (
    get_dashboard_summary,
    get_category_spending,
    get_recent_expenses,
)


def dashboard(request):
    template_name = "dashboard/index.html"
    context = get_dashboard_summary()
    context["category_spending"] = get_category_spending()
    context["recent_expenses"] = get_recent_expenses()

    return render(request, template_name, context)