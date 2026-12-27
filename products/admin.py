from django.contrib import admin
from .models import Product, ProductCategory


@admin.register(ProductCategory)
class ProductCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "icon")
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "code",
        "category",
        "dosage_form",
        "is_prescription_only",
        "is_featured",
        "is_active",
    )
    list_filter = ("category", "dosage_form", "is_prescription_only", "is_featured", "is_active")
    search_fields = ("name", "code", "composition", "description")
    prepopulated_fields = {"slug": ("name",)}
