from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import render

from products.models import Product
from .models import DistributorProfile


def distributor_info(request):
    approved_regions = (
        DistributorProfile.objects.filter(status="approved")
        .values_list("region", flat=True)
        .distinct()
        .order_by("region")
    )
    region_filter = request.GET.get("region", "").strip()
    distributors = DistributorProfile.objects.filter(status="approved")
    if region_filter:
        distributors = distributors.filter(region=region_filter)

    return render(
        request,
        "distributors/info.html",
        {
            "distributors": distributors,
            "regions": approved_regions,
            "selected_region": region_filter,
        },
    )


@login_required
def distributor_portal(request):
    profile = getattr(request.user, "distributor_profile", None)
    if not request.user.is_staff and (profile is None or profile.status != "approved"):
        raise PermissionDenied("Approved distributor account required to access this portal.")

    catalog = Product.objects.filter(is_active=True).select_related("category")
    return render(
        request,
        "distributors/portal.html",
        {
            "profile": profile,
            "catalog": catalog,
        },
    )
