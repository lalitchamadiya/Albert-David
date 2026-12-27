from django.db import models
from django.utils.text import slugify

# Create your models here.

class ProductCategory(models.Model):
    """Therapeutic or formulation category for pharmaceutical products."""

    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    description = models.TextField(blank=True)
    icon = models.CharField(
        max_length=60,
        default="bi-capsule",
        help_text="Bootstrap icon class name, e.g. bi-capsule or bi-droplet",
    )

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "Product categories"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Product(models.Model):
    """Pharmaceutical product catalog item."""

    DOSAGE_FORMS = [
        ("tablet", "Tablet"),
        ("capsule", "Capsule"),
        ("injection", "Injection / IV"),
        ("syrup", "Syrup / Oral Liquid"),
        ("ointment", "Ointment / Cream"),
        ("drops", "Drops"),
    ]

    category = models.ForeignKey(
        ProductCategory, on_delete=models.PROTECT, related_name="products"
    )
    name = models.CharField(max_length=160)
    slug = models.SlugField(max_length=180, unique=True, blank=True)
    code = models.CharField(max_length=40, unique=True, help_text="Internal SKU / Product code")
    dosage_form = models.CharField(max_length=20, choices=DOSAGE_FORMS, default="tablet")
    composition = models.CharField(max_length=255)
    strength = models.CharField(max_length=100, blank=True)
    pack_size = models.CharField(max_length=100, blank=True)
    description = models.TextField()
    indications = models.TextField(blank=True, help_text="Primary therapeutic indications")
    storage_info = models.CharField(
        max_length=200, default="Store in a cool, dry place below 25°C."
    )
    image = models.ImageField(upload_to="products/", blank=True, null=True)
    is_prescription_only = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name)[:160]
            slug = base
            counter = 1
            while Product.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} ({self.code})"
