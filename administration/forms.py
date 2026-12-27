from django import forms

from core.models import CompanyActivity
from distributors.models import DistributorProfile
from products.models import Product
from services.models import HealthcareService


class StyledModelForm(forms.ModelForm):
    """Applies consistent Bootstrap/custom theme classes to all fields."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                widget.attrs["class"] = "form-check-input"
            elif isinstance(widget, forms.Select):
                widget.attrs["class"] = "form-select"
            elif isinstance(widget, forms.ClearableFileInput):
                widget.attrs["class"] = "form-control"
            else:
                existing = widget.attrs.get("class", "")
                widget.attrs["class"] = f"{existing} form-control".strip()


class ProductForm(StyledModelForm):
    class Meta:
        model = Product
        fields = [
            "name",
            "code",
            "category",
            "dosage_form",
            "composition",
            "strength",
            "pack_size",
            "description",
            "indications",
            "storage_info",
            "image",
            "is_prescription_only",
            "is_featured",
            "is_active",
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
            "indications": forms.Textarea(attrs={"rows": 3}),
        }


class HealthcareServiceForm(StyledModelForm):
    class Meta:
        model = HealthcareService
        fields = [
            "title",
            "service_type",
            "short_description",
            "description",
            "icon",
            "image",
            "display_order",
            "is_active",
        ]
        widgets = {
            "short_description": forms.Textarea(attrs={"rows": 2}),
            "description": forms.Textarea(attrs={"rows": 5}),
            "icon": forms.TextInput(attrs={"placeholder": "e.g. bi-heart-pulse"}),
        }


class CompanyActivityForm(StyledModelForm):
    class Meta:
        model = CompanyActivity
        fields = [
            "title",
            "category",
            "event_date",
            "summary",
            "content",
            "image",
            "is_featured",
            "is_published",
        ]
        widgets = {
            "event_date": forms.DateInput(attrs={"type": "date"}),
            "summary": forms.Textarea(attrs={"rows": 2}),
            "content": forms.Textarea(attrs={"rows": 6}),
        }


class DistributorForm(StyledModelForm):
    class Meta:
        model = DistributorProfile
        fields = [
            "company_name",
            "contact_person",
            "email",
            "phone",
            "license_number",
            "region",
            "city",
            "state",
            "address",
            "status",
            "user",
            "notes",
        ]
        widgets = {
            "address": forms.Textarea(attrs={"rows": 2}),
            "notes": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["user"].required = False
        self.fields["user"].empty_label = "— Optional linked login account —"

