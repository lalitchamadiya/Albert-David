from django.contrib import admin
from .models import CompanyActivity


@admin.register(CompanyActivity)
class CompanyActivityAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "event_date", "is_featured", "is_published")
    list_filter = ("category", "is_featured", "is_published")
    search_fields = ("title", "summary", "content")
    prepopulated_fields = {"slug": ("title",)}
    date_hierarchy = "event_date"
