from django import forms
from .models import QuoteRequest

# Form for booking solar site survey / quote request with a selected vendor
class QuoteRequestForm(forms.ModelForm):
    class Meta:
        model = QuoteRequest
        fields = [
            'vendor',
            'calculation',
            'customer_name',
            'customer_email',
            'customer_phone',
            'installation_address',
            'system_size_kw',
            'estimated_total_cost',
            'notes'
        ]
        widgets = {
            'vendor': forms.HiddenInput(),
            'calculation': forms.HiddenInput(),
            'system_size_kw': forms.HiddenInput(),
            'estimated_total_cost': forms.HiddenInput(),
            'customer_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Your Full Name',
                'required': 'required'
            }),
            'customer_email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'name@example.com',
                'required': 'required'
            }),
            'customer_phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+91 98765 43210',
                'required': 'required'
            }),
            'installation_address': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2,
                'placeholder': 'Property address, City, ZIP code',
                'required': 'required'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2,
                'placeholder': 'Any specific roof requirements, battery backup preference, or best time to call...'
            })
        }

    def clean_customer_phone(self):
        import re
        phone = self.cleaned_data.get('customer_phone', '').strip()
        if re.search(r'[a-zA-Z]', phone):
            raise forms.ValidationError("Phone number cannot contain letters.")
        cleaned = re.sub(r'[\s\-\(\)]', '', phone)
        digits_only = re.sub(r'^\+91', '', cleaned)
        digits_only = re.sub(r'^\+', '', digits_only)
        if not digits_only.isdigit() or len(digits_only) < 10 or len(digits_only) > 15:
            raise forms.ValidationError("Please enter a valid phone number (at least 10 digits).")
        return phone

