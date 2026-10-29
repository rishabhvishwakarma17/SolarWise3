from django import forms
from .models import QuoteRequest

class QuoteRequestForm(forms.ModelForm):
    """
    Form allowing users to request a formal quote and free site survey from a selected solar vendor.
    """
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
                'placeholder': '+1 (555) 234-5678',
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
            }),
        }
