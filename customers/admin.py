from django.contrib import admin
from .models import CustomerProfile


@admin.register(CustomerProfile)
class CustomerProfileAdmin(admin.ModelAdmin):
    list_display = ("full_name", "user", "organization", "city", "state", "created_at")
    search_fields = ("full_name", "user__username", "user__email", "organization", "city")
