from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import redirect, render

from enquiries.models import Enquiry
from .forms import CustomerProfileForm, CustomerRegistrationForm
from .models import CustomerProfile


def register(request):
    if request.user.is_authenticated:
        return redirect("customers:portal")

    if request.method == "POST":
        form = CustomerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.email = form.cleaned_data["email"]
            user.save()
            full_name = f"{user.first_name} {user.last_name}".strip() or user.username
            CustomerProfile.objects.create(
                user=user,
                full_name=full_name,
                phone=form.cleaned_data.get("phone", ""),
                organization=form.cleaned_data.get("organization", ""),
            )
            login(request, user)
            messages.success(request, "Account created successfully. Welcome to Albert David PIMS!")
            return redirect("customers:portal")
        messages.error(request, "Please correct the errors below to complete registration.")
    else:
        form = CustomerRegistrationForm()

    return render(request, "customers/register.html", {"form": form})


@login_required
def customer_portal(request):
    profile, _ = CustomerProfile.objects.get_or_create(
        user=request.user,
        defaults={"full_name": request.user.get_full_name() or request.user.username},
    )
    enquiry_filter = Q(submitted_by=request.user)
    if request.user.email:
        enquiry_filter |= Q(email__iexact=request.user.email)
    enquiries = Enquiry.objects.filter(enquiry_filter).select_related("product").distinct()

    if request.method == "POST":
        form = CustomerProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile details have been updated.")
            return redirect("customers:portal")
        messages.error(request, "Unable to update profile. Please check the form fields.")
    else:
        form = CustomerProfileForm(instance=profile)

    distributor_profile = getattr(request.user, "distributor_profile", None)
    return render(
        request,
        "customers/portal.html",
        {
            "profile": profile,
            "form": form,
            "enquiries": enquiries,
            "is_distributor": distributor_profile is not None
            and distributor_profile.status == "approved",
        },
    )
