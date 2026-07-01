from django.contrib import admin
from .models import Branch


@admin.register(Branch)
class BranchAdmin(admin.ModelAdmin):
    list_display = ("id", "branch_name", "city", "address", "created_at")
    search_fields = ("branch_name", "city")
