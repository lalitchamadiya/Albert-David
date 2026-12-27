from django.contrib import messages
from django.shortcuts import redirect, render

from products.models import Product
from .forms import EnquiryForm


def enquiry_create(request):
    initial = {}
    product_slug = request.GET.get("product", "").strip()
    if product_slug:
        product = Product.objects.filter(slug=product_slug, is_active=True).first()
        if product:
            initial["product"] = product
            initial["enquiry_type"] = "product"
            initial["subject"] = f"Enquiry about {product.name}"

    if request.user.is_authenticated:
        initial.setdefault("full_name", request.user.get_full_name() or request.user.username)
        initial.setdefault("email", request.user.email)

    if request.method == "POST":
        form = EnquiryForm(request.POST)
        if form.is_valid():
            enquiry = form.save(commit=False)
            if request.user.is_authenticated:
                enquiry.submitted_by = request.user
            enquiry.save()
            request.session["last_enquiry_id"] = enquiry.pk
            messages.success(
                request,
                "Your enquiry has been submitted successfully. Our team will respond shortly.",
            )
            return redirect("enquiries:success")
        messages.error(request, "Please review the highlighted fields and try again.")
    else:
        form = EnquiryForm(initial=initial)

    return render(request, "enquiries/form.html", {"form": form})


def enquiry_success(request):
    enquiry_id = request.session.get("last_enquiry_id")
    return render(request, "enquiries/success.html", {"enquiry_id": enquiry_id})
