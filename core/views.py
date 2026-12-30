from django.shortcuts import get_object_or_404, render

from products.models import Product, ProductCategory
from services.models import HealthcareService
from .models import CompanyActivity


def home(request):
    featured_products = (
        Product.objects.filter(is_active=True)
        .select_related("category")
        .order_by("-is_featured", "name")[:6]
    )
    featured_services = HealthcareService.objects.filter(is_active=True).order_by(
        "display_order", "title"
    )[:4]
    recent_activities = CompanyActivity.objects.filter(is_published=True)[:3]

    stats = {
        "product_count": Product.objects.filter(is_active=True).count(),
        "category_count": ProductCategory.objects.count(),
        "service_count": HealthcareService.objects.filter(is_active=True).count(),
        "activity_count": CompanyActivity.objects.filter(is_published=True).count(),
    }

    return render(
        request,
        "core/home.html",
        {
            "featured_products": featured_products,
            "featured_services": featured_services,
            "recent_activities": recent_activities,
            "stats": stats,
        },
    )


def about(request):
    stats = {
        "product_count": Product.objects.filter(is_active=True).count(),
        "category_count": ProductCategory.objects.count(),
        "service_count": HealthcareService.objects.filter(is_active=True).count(),
        "activity_count": CompanyActivity.objects.filter(is_published=True).count(),
    }
    return render(request, "core/about.html", {"stats": stats})


def activities_list(request):
    category = request.GET.get("category", "").strip()
    queryset = CompanyActivity.objects.filter(is_published=True)
    if category in dict(CompanyActivity.CATEGORY_CHOICES):
        queryset = queryset.filter(category=category)

    return render(
        request,
        "core/activities.html",
        {
            "activities": queryset,
            "categories": CompanyActivity.CATEGORY_CHOICES,
            "selected_category": category,
        },
    )


def activity_detail(request, slug):
    activity = get_object_or_404(CompanyActivity, slug=slug, is_published=True)
    recent_activities = (
        CompanyActivity.objects.filter(is_published=True)
        .exclude(pk=activity.pk)[:3]
    )
    return render(
        request,
        "core/activity_detail.html",
        {"activity": activity, "recent_activities": recent_activities},
    )


def contact(request):
    return render(request, "core/contact.html")
