from django.db import models
from django.utils.text import slugify


class HealthcareService(models.Model):
    """Healthcare and pharmaceutical support service offered by Albert David."""

    SERVICE_TYPES = [
        ("manufacturing", "Contract Manufacturing"),
        ("quality", "Quality Assurance & Testing"),
        ("medical", "Medical Information Support"),
        ("supply", "Hospital & Supply Chain"),
    ]

    title = models.CharField(max_length=150)
    slug = models.SlugField(max_length=170, unique=True, blank=True)
    service_type = models.CharField(max_length=30, choices=SERVICE_TYPES, default="medical")
    short_description = models.CharField(max_length=260)
    description = models.TextField()
    icon = models.CharField(max_length=60, default="bi-heart-pulse")
    image = models.ImageField(upload_to="services/", blank=True, null=True)
    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["display_order", "title"]

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)[:150]
            slug = base
            counter = 1
            while HealthcareService.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title
