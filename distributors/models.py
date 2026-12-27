from django.conf import settings
from django.db import models


class DistributorProfile(models.Model):
    """Authorized distributor record linked optionally to a Django user account."""

    STATUS_CHOICES = [
        ("pending", "Pending Verification"),
        ("approved", "Approved"),
        ("suspended", "Suspended"),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="distributor_profile",
    )
    company_name = models.CharField(max_length=180)
    contact_person = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=25)
    license_number = models.CharField(max_length=80, unique=True)
    region = models.CharField(max_length=100)
    city = models.CharField(max_length=80)
    state = models.CharField(max_length=80)
    address = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["company_name"]

    def __str__(self):
        return f"{self.company_name} ({self.region})"
