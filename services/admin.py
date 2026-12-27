from django.contrib import admin
from .models import HealthcareService


@admin.register(HealthcareService)
class HealthcareServiceAdmin(admin.ModelAdmin):
    list_display = ("title", "service_type", "display_order", "is_active")
    list_filter = ("service_type", "is_active")
    search_fields = ("title", "short_description", "description")
    prepopulated_fields = {"slug": ("title",)}
