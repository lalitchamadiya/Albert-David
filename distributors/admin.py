from django.contrib import admin
from .models import DistributorProfile


@admin.register(DistributorProfile)
class DistributorProfileAdmin(admin.ModelAdmin):
    list_display = ("company_name", "contact_person", "region", "city", "license_number", "status")
    list_filter = ("status", "region", "state")
    search_fields = ("company_name", "contact_person", "email", "license_number", "city")
