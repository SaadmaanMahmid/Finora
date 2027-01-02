from django.contrib import admin
from django.urls import path, include


admin.site.site_header = "Finora Administration"
admin.site.site_title = "Finora Admin"
admin.site.index_title = "Financial Management"


urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("expenses.urls"))
]