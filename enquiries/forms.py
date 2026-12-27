import re
from django import forms
from products.models import Product
from .models import Enquiry


class EnquiryForm(forms.ModelForm):
    class Meta:
        model = Enquiry
        fields = [
            "full_name",
            "email",
            "phone",
            "organization",
            "enquiry_type",
            "product",
            "subject",
            "message",
        ]
        widgets = {
            "full_name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Your full name"}),
            "email": forms.EmailInput(attrs={"class": "form-control", "placeholder": "you@example.com"}),
            "phone": forms.TextInput(attrs={"class": "form-control", "placeholder": "+91 98765 43210"}),
            "organization": forms.TextInput(attrs={"class": "form-control", "placeholder": "Hospital, pharmacy, or company (optional)"}),
            "enquiry_type": forms.Select(attrs={"class": "form-select"}),
            "product": forms.Select(attrs={"class": "form-select"}),
            "subject": forms.TextInput(attrs={"class": "form-control", "placeholder": "Brief subject of your enquiry"}),
            "message": forms.Textarea(attrs={"class": "form-control", "rows": 5, "placeholder": "Share details about your enquiry..."}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["product"].queryset = Product.objects.filter(is_active=True)
        self.fields["product"].required = False
        self.fields["product"].empty_label = "— Select a product (optional) —"

    def clean_phone(self):
        phone = self.cleaned_data.get("phone", "").strip()
        if phone and not re.fullmatch(r"[0-9+\-\s()]{7,20}", phone):
            raise forms.ValidationError("Please enter a valid phone number.")
        return phone

    def clean_message(self):
        message = self.cleaned_data.get("message", "").strip()
        if len(message) < 15:
            raise forms.ValidationError("Please provide at least 15 characters in your message.")
        return message

