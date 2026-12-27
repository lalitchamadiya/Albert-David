from django.db import models
from django.utils.text import slugify


class CompanyActivity(models.Model):
    """Represents company news, milestones, healthcare camps, and corporate activities."""

    CATEGORY_CHOICES = [
        ("news", "Company News"),
        ("event", "Healthcare Event"),
        ("research", "R&D Milestone"),
        ("csr", "Community Outreach"),
    ]

    title = models.CharField(max_length=180)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default="news")
    summary = models.CharField(max_length=280)
    content = models.TextField()
    image = models.ImageField(upload_to="activities/", blank=True, null=True)
    event_date = models.DateField()
    is_featured = models.BooleanField(default=False)
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-event_date", "-created_at"]
        verbose_name_plural = "Company activities"

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)[:180]
            slug = base
            counter = 1
            while CompanyActivity.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title
