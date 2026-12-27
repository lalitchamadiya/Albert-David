from django.shortcuts import get_object_or_404, render
from .models import HealthcareService


def service_list(request):
    service_type = request.GET.get("type", "").strip()
    services = HealthcareService.objects.filter(is_active=True)
    if service_type in dict(HealthcareService.SERVICE_TYPES):
        services = services.filter(service_type=service_type)

    return render(
        request,
        "services/list.html",
        {
            "services": services,
            "service_types": HealthcareService.SERVICE_TYPES,
            "selected_type": service_type,
        },
    )


def service_detail(request, slug):
    service = get_object_or_404(HealthcareService, slug=slug, is_active=True)
    other_services = HealthcareService.objects.filter(is_active=True).exclude(pk=service.pk)[:3]
    return render(
        request,
        "services/detail.html",
        {"service": service, "other_services": other_services},
    )
