from django.db.models import Q
from django.shortcuts import get_object_or_404, render

from .models import Product, ProductCategory


def product_list(request):
    query = request.GET.get("q", "").strip()
    category_slug = request.GET.get("category", "").strip()
    dosage_form = request.GET.get("form", "").strip()

    products = Product.objects.filter(is_active=True).select_related("category")

    if query:
        products = products.filter(
            Q(name__icontains=query)
            | Q(composition__icontains=query)
            | Q(code__icontains=query)
            | Q(description__icontains=query)
        )
    if category_slug:
        products = products.filter(category__slug=category_slug)
    if dosage_form in dict(Product.DOSAGE_FORMS):
        products = products.filter(dosage_form=dosage_form)

    categories = ProductCategory.objects.all()

    return render(
        request,
        "products/list.html",
        {
            "products": products,
            "categories": categories,
            "dosage_forms": Product.DOSAGE_FORMS,
            "query": query,
            "selected_category": category_slug,
            "selected_form": dosage_form,
        },
    )


def product_detail(request, slug):
    product = get_object_or_404(
        Product.objects.select_related("category"), slug=slug, is_active=True
    )
    related_products = (
        Product.objects.filter(category=product.category, is_active=True)
        .exclude(pk=product.pk)[:3]
    )
    return render(
        request,
        "products/detail.html",
        {"product": product, "related_products": related_products},
    )
