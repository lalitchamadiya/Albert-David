from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from core.models import CompanyActivity
from customers.models import CustomerProfile
from distributors.models import DistributorProfile
from enquiries.models import Enquiry
from products.models import Product, ProductCategory
from services.models import HealthcareService
from .forms import (
    CompanyActivityForm,
    DistributorForm,
    HealthcareServiceForm,
    ProductForm,
)


def _ensure_staff(user):
    if not user.is_staff:
        raise PermissionDenied("Administrator access required.")


@login_required
def dashboard(request):
    _ensure_staff(request.user)

    metrics = {
        "products": Product.objects.count(),
        "active_products": Product.objects.filter(is_active=True).count(),
        "categories": ProductCategory.objects.count(),
        "services": HealthcareService.objects.count(),
        "enquiries_total": Enquiry.objects.count(),
        "enquiries_new": Enquiry.objects.filter(status="new").count(),
        "distributors": DistributorProfile.objects.count(),
        "distributors_approved": DistributorProfile.objects.filter(status="approved").count(),
        "customers": CustomerProfile.objects.count(),
        "activities": CompanyActivity.objects.count(),
    }
    recent_enquiries = Enquiry.objects.select_related("product")[:10]
    distributors = DistributorProfile.objects.all()[:8]

    return render(
        request,
        "administration/dashboard.html",
        {
            "metrics": metrics,
            "recent_enquiries": recent_enquiries,
            "distributors": distributors,
            "status_choices": Enquiry.STATUS_CHOICES,
            "active_tab": "dashboard",
        },
    )


# ---------------------------------------------------------------------------
# Enquiries Management
# ---------------------------------------------------------------------------
@login_required
def enquiries_list(request):
    _ensure_staff(request.user)
    status_filter = request.GET.get("status", "").strip()
    type_filter = request.GET.get("type", "").strip()
    query = request.GET.get("q", "").strip()

    enquiries = Enquiry.objects.select_related("product")
    if status_filter in dict(Enquiry.STATUS_CHOICES):
        enquiries = enquiries.filter(status=status_filter)
    if type_filter in dict(Enquiry.ENQUIRY_TYPES):
        enquiries = enquiries.filter(enquiry_type=type_filter)
    if query:
        enquiries = enquiries.filter(
            Q(full_name__icontains=query)
            | Q(email__icontains=query)
            | Q(subject__icontains=query)
            | Q(organization__icontains=query)
        )

    return render(
        request,
        "administration/enquiries.html",
        {
            "enquiries": enquiries,
            "status_choices": Enquiry.STATUS_CHOICES,
            "type_choices": Enquiry.ENQUIRY_TYPES,
            "selected_status": status_filter,
            "selected_type": type_filter,
            "query": query,
            "active_tab": "enquiries",
        },
    )


@login_required
def enquiry_detail(request, pk):
    _ensure_staff(request.user)
    enquiry = get_object_or_404(Enquiry.objects.select_related("product"), pk=pk)
    return render(
        request,
        "administration/enquiry_detail.html",
        {
            "enquiry": enquiry,
            "status_choices": Enquiry.STATUS_CHOICES,
            "active_tab": "enquiries",
        },
    )


@login_required
@require_POST
def update_enquiry_status(request, pk):
    _ensure_staff(request.user)
    enquiry = get_object_or_404(Enquiry, pk=pk)
    new_status = request.POST.get("status", "").strip()
    valid_statuses = dict(Enquiry.STATUS_CHOICES)
    if new_status in valid_statuses:
        enquiry.status = new_status
        enquiry.save(update_fields=["status", "updated_at"])
        messages.success(
            request,
            f"Enquiry '{enquiry.subject}' marked as {valid_statuses[new_status]}.",
        )
    else:
        messages.error(request, "Invalid enquiry status selected.")

    next_url = request.POST.get("next", "").strip()
    if next_url and next_url.startswith("/administration/"):
        return redirect(next_url)
    return redirect("administration:dashboard")


# ---------------------------------------------------------------------------
# Products Management
# ---------------------------------------------------------------------------
@login_required
def products_list(request):
    _ensure_staff(request.user)
    query = request.GET.get("q", "").strip()
    category_id = request.GET.get("category", "").strip()

    products = Product.objects.select_related("category")
    if query:
        products = products.filter(
            Q(name__icontains=query) | Q(code__icontains=query) | Q(composition__icontains=query)
        )
    if category_id.isdigit():
        products = products.filter(category_id=int(category_id))

    return render(
        request,
        "administration/products.html",
        {
            "products": products,
            "categories": ProductCategory.objects.all(),
            "query": query,
            "selected_category": category_id,
            "active_tab": "products",
        },
    )


@login_required
def product_create(request):
    _ensure_staff(request.user)
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save()
            messages.success(request, f"Product '{product.name}' created successfully.")
            return redirect("administration:products")
        messages.error(request, "Please fix the errors below.")
    else:
        form = ProductForm()

    return render(
        request,
        "administration/form.html",
        {
            "form": form,
            "page_title": "Add Pharmaceutical Product",
            "page_subtitle": "Add a new formulation to the public catalog.",
            "back_url": reverse("administration:products"),
            "back_label": "Back to Products",
            "submit_label": "Create Product",
            "active_tab": "products",
        },
    )


@login_required
def product_edit(request, pk):
    _ensure_staff(request.user)
    product = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, f"Product '{product.name}' updated successfully.")
            return redirect("administration:products")
        messages.error(request, "Please fix the errors below.")
    else:
        form = ProductForm(instance=product)

    return render(
        request,
        "administration/form.html",
        {
            "form": form,
            "object": product,
            "page_title": f"Edit Product: {product.name}",
            "page_subtitle": f"SKU: {product.code}",
            "back_url": reverse("administration:products"),
            "back_label": "Back to Products",
            "submit_label": "Save Changes",
            "active_tab": "products",
        },
    )


@login_required
@require_POST
def product_delete(request, pk):
    _ensure_staff(request.user)
    product = get_object_or_404(Product, pk=pk)
    name = product.name
    product.delete()
    messages.success(request, f"Product '{name}' has been deleted.")
    return redirect("administration:products")


# ---------------------------------------------------------------------------
# Healthcare Services Management
# ---------------------------------------------------------------------------
@login_required
def services_list(request):
    _ensure_staff(request.user)
    services = HealthcareService.objects.all()
    return render(
        request,
        "administration/services.html",
        {
            "services": services,
            "active_tab": "services",
        },
    )


@login_required
def service_create(request):
    _ensure_staff(request.user)
    if request.method == "POST":
        form = HealthcareServiceForm(request.POST, request.FILES)
        if form.is_valid():
            service = form.save()
            messages.success(request, f"Service '{service.title}' created successfully.")
            return redirect("administration:services")
        messages.error(request, "Please fix the errors below.")
    else:
        form = HealthcareServiceForm()

    return render(
        request,
        "administration/form.html",
        {
            "form": form,
            "page_title": "Add Healthcare Service",
            "page_subtitle": "Publish a new pharmaceutical or healthcare capability.",
            "back_url": reverse("administration:services"),
            "back_label": "Back to Services",
            "submit_label": "Create Service",
            "active_tab": "services",
        },
    )


@login_required
def service_edit(request, pk):
    _ensure_staff(request.user)
    service = get_object_or_404(HealthcareService, pk=pk)
    if request.method == "POST":
        form = HealthcareServiceForm(request.POST, request.FILES, instance=service)
        if form.is_valid():
            form.save()
            messages.success(request, f"Service '{service.title}' updated successfully.")
            return redirect("administration:services")
        messages.error(request, "Please fix the errors below.")
    else:
        form = HealthcareServiceForm(instance=service)

    return render(
        request,
        "administration/form.html",
        {
            "form": form,
            "object": service,
            "page_title": f"Edit Service: {service.title}",
            "page_subtitle": service.get_service_type_display(),
            "back_url": reverse("administration:services"),
            "back_label": "Back to Services",
            "submit_label": "Save Changes",
            "active_tab": "services",
        },
    )


@login_required
@require_POST
def service_delete(request, pk):
    _ensure_staff(request.user)
    service = get_object_or_404(HealthcareService, pk=pk)
    title = service.title
    service.delete()
    messages.success(request, f"Service '{title}' has been deleted.")
    return redirect("administration:services")


# ---------------------------------------------------------------------------
# Company Activities Management
# ---------------------------------------------------------------------------
@login_required
def activities_list(request):
    _ensure_staff(request.user)
    activities = CompanyActivity.objects.all()
    return render(
        request,
        "administration/activities.html",
        {
            "activities": activities,
            "active_tab": "activities",
        },
    )


@login_required
def activity_create(request):
    _ensure_staff(request.user)
    if request.method == "POST":
        form = CompanyActivityForm(request.POST, request.FILES)
        if form.is_valid():
            activity = form.save()
            messages.success(request, f"Activity '{activity.title}' posted successfully.")
            return redirect("administration:activities")
        messages.error(request, "Please fix the errors below.")
    else:
        form = CompanyActivityForm()

    return render(
        request,
        "administration/form.html",
        {
            "form": form,
            "page_title": "Post Company Activity",
            "page_subtitle": "Share company news, healthcare events, R&D milestones, or outreach.",
            "back_url": reverse("administration:activities"),
            "back_label": "Back to Activities",
            "submit_label": "Publish Activity",
            "active_tab": "activities",
        },
    )


@login_required
def activity_edit(request, pk):
    _ensure_staff(request.user)
    activity = get_object_or_404(CompanyActivity, pk=pk)
    if request.method == "POST":
        form = CompanyActivityForm(request.POST, request.FILES, instance=activity)
        if form.is_valid():
            form.save()
            messages.success(request, f"Activity '{activity.title}' updated successfully.")
            return redirect("administration:activities")
        messages.error(request, "Please fix the errors below.")
    else:
        form = CompanyActivityForm(instance=activity)

    return render(
        request,
        "administration/form.html",
        {
            "form": form,
            "object": activity,
            "page_title": f"Edit Activity: {activity.title}",
            "page_subtitle": activity.get_category_display(),
            "back_url": reverse("administration:activities"),
            "back_label": "Back to Activities",
            "submit_label": "Save Changes",
            "active_tab": "activities",
        },
    )


@login_required
@require_POST
def activity_delete(request, pk):
    _ensure_staff(request.user)
    activity = get_object_or_404(CompanyActivity, pk=pk)
    title = activity.title
    activity.delete()
    messages.success(request, f"Activity '{title}' has been deleted.")
    return redirect("administration:activities")


# ---------------------------------------------------------------------------
# Distributors Management
# ---------------------------------------------------------------------------
@login_required
def distributors_list(request):
    _ensure_staff(request.user)
    status_filter = request.GET.get("status", "").strip()
    query = request.GET.get("q", "").strip()

    distributors = DistributorProfile.objects.select_related("user")
    if status_filter in dict(DistributorProfile.STATUS_CHOICES):
        distributors = distributors.filter(status=status_filter)
    if query:
        distributors = distributors.filter(
            Q(company_name__icontains=query)
            | Q(contact_person__icontains=query)
            | Q(license_number__icontains=query)
            | Q(city__icontains=query)
            | Q(region__icontains=query)
        )

    return render(
        request,
        "administration/distributors.html",
        {
            "distributors": distributors,
            "status_choices": DistributorProfile.STATUS_CHOICES,
            "selected_status": status_filter,
            "query": query,
            "active_tab": "distributors",
        },
    )


@login_required
def distributor_create(request):
    _ensure_staff(request.user)
    if request.method == "POST":
        form = DistributorForm(request.POST)
        if form.is_valid():
            dist = form.save()
            messages.success(request, f"Distributor '{dist.company_name}' added successfully.")
            return redirect("administration:distributors")
        messages.error(request, "Please fix the errors below.")
    else:
        form = DistributorForm()

    return render(
        request,
        "administration/form.html",
        {
            "form": form,
            "page_title": "Add Distributor",
            "page_subtitle": "Register a regional distributor record.",
            "back_url": reverse("administration:distributors"),
            "back_label": "Back to Distributors",
            "submit_label": "Save Distributor",
            "active_tab": "distributors",
        },
    )


@login_required
def distributor_edit(request, pk):
    _ensure_staff(request.user)
    dist = get_object_or_404(DistributorProfile, pk=pk)
    if request.method == "POST":
        form = DistributorForm(request.POST, instance=dist)
        if form.is_valid():
            form.save()
            messages.success(request, f"Distributor '{dist.company_name}' updated successfully.")
            return redirect("administration:distributors")
        messages.error(request, "Please fix the errors below.")
    else:
        form = DistributorForm(instance=dist)

    return render(
        request,
        "administration/form.html",
        {
            "form": form,
            "object": dist,
            "page_title": f"Edit Distributor: {dist.company_name}",
            "page_subtitle": f"License: {dist.license_number}",
            "back_url": reverse("administration:distributors"),
            "back_label": "Back to Distributors",
            "submit_label": "Save Changes",
            "active_tab": "distributors",
        },
    )


@login_required
@require_POST
def distributor_status(request, pk):
    _ensure_staff(request.user)
    dist = get_object_or_404(DistributorProfile, pk=pk)
    new_status = request.POST.get("status", "").strip()
    valid = dict(DistributorProfile.STATUS_CHOICES)
    if new_status in valid:
        dist.status = new_status
        dist.save(update_fields=["status"])
        messages.success(
            request,
            f"Distributor '{dist.company_name}' status updated to {valid[new_status]}.",
        )
    else:
        messages.error(request, "Invalid distributor status selected.")
    return redirect("administration:distributors")


@login_required
@require_POST
def distributor_delete(request, pk):
    _ensure_staff(request.user)
    dist = get_object_or_404(DistributorProfile, pk=pk)
    name = dist.company_name
    dist.delete()
    messages.success(request, f"Distributor '{name}' has been deleted.")
    return redirect("administration:distributors")


# ---------------------------------------------------------------------------
# Customers Records
# ---------------------------------------------------------------------------
@login_required
def customers_list(request):
    _ensure_staff(request.user)
    query = request.GET.get("q", "").strip()
    customers = CustomerProfile.objects.select_related("user")
    if query:
        customers = customers.filter(
            Q(full_name__icontains=query)
            | Q(user__username__icontains=query)
            | Q(user__email__icontains=query)
            | Q(organization__icontains=query)
            | Q(city__icontains=query)
        )

    return render(
        request,
        "administration/customers.html",
        {
            "customers": customers,
            "query": query,
            "active_tab": "customers",
        },
    )


@login_required
def customer_detail(request, pk):
    _ensure_staff(request.user)
    customer = get_object_or_404(CustomerProfile.objects.select_related("user"), pk=pk)
    enquiry_filter = Q(submitted_by=customer.user)
    if customer.user.email:
        enquiry_filter |= Q(email__iexact=customer.user.email)
    enquiries = Enquiry.objects.filter(enquiry_filter).select_related("product").distinct()

    return render(
        request,
        "administration/customer_detail.html",
        {
            "customer": customer,
            "enquiries": enquiries,
            "active_tab": "customers",
        },
    )
