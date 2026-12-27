from django.conf import settings
from django.db import models
from products.models import Product


class Enquiry(models.Model):
    """Customer, distributor, product, or general enquiry submitted via the platform."""

    ENQUIRY_TYPES = [
        ("general", "General Enquiry"),
        ("product", "Product Information"),
        ("distributor", "Distributor Partnership"),
        ("customer", "Customer Support"),
    ]

    STATUS_CHOICES = [
        ("new", "New"),
        ("in_review", "In Review"),
        ("resolved", "Resolved"),
    ]

    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="enquiries",
    )
    full_name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    organization = models.CharField(max_length=150, blank=True)
    enquiry_type = models.CharField(max_length=20, choices=ENQUIRY_TYPES, default="general")
    product = models.ForeignKey(
        Product,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="enquiries",
    )
    subject = models.CharField(max_length=180)
    message = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="new")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "Enquiries"

    def __str__(self):
        return f"{self.subject} — {self.full_name} ({self.get_status_display()})"
