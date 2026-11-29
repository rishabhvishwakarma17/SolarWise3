from django import forms
from .models import QuoteRequest, VendorReview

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
                'placeholder': 'House/Building No., Street, City, PIN Code',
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


# Form for submitting customer feedback and verified reviews for vendors
class VendorReviewForm(forms.ModelForm):
    RATING_CHOICES = [
        (5, '⭐⭐⭐⭐⭐ 5 Stars - Outstanding Installation & Service'),
        (4, '⭐⭐⭐⭐ 4 Stars - Very Good Experience'),
        (3, '⭐⭐⭐ 3 Stars - Average / Met Expectations'),
        (2, '⭐⭐ 2 Stars - Below Average'),
        (1, '⭐ 1 Star - Unsatisfactory'),
    ]

    CATEGORY_CHOICES = [
        (5, '⭐⭐⭐⭐⭐ 5 Stars - Excellent'),
        (4, '⭐⭐⭐⭐ 4 Stars - Good'),
        (3, '⭐⭐⭐ 3 Stars - Average'),
        (2, '⭐⭐ 2 Stars - Needs Improvement'),
        (1, '⭐ 1 Star - Unsatisfactory'),
    ]

    rating = forms.ChoiceField(
        choices=RATING_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control', 'required': 'required'}),
        label="Overall Vendor Rating *"
    )
    workmanship_rating = forms.ChoiceField(
        choices=CATEGORY_CHOICES,
        initial=5,
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="Hardware Mounting & Workmanship Quality"
    )
    timeliness_rating = forms.ChoiceField(
        choices=CATEGORY_CHOICES,
        initial=5,
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="Adherence to Installation Timetable"
    )
    support_rating = forms.ChoiceField(
        choices=CATEGORY_CHOICES,
        initial=5,
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="DISCOM Net-Metering & Subsidy Assistance"
    )

    class Meta:
        model = VendorReview
        fields = [
            'rating',
            'workmanship_rating',
            'timeliness_rating',
            'support_rating',
            'comment',
            'customer_name',
            'customer_city',
            'system_size_kw',
        ]
        widgets = {
            'comment': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Tell other property owners about your experience with this installer...',
                'required': 'required'
            }),
            'customer_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Your Name',
                'required': 'required'
            }),
            'customer_city': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'City / District (e.g., Bhopal, Indore, Bengaluru)',
            }),
            'system_size_kw': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.1',
                'placeholder': 'Installed System Size in kW (e.g., 3.0)',
            }),
        }

    def clean_rating(self):
        try:
            val = int(self.cleaned_data.get('rating'))
        except (ValueError, TypeError):
            raise forms.ValidationError("Please choose a valid rating.")
        if val not in [1, 2, 3, 4, 5]:
            raise forms.ValidationError("Rating must be 1, 2, 3, 4, or 5 stars.")
        return float(val)

    def clean_comment(self):
        comment = self.cleaned_data.get('comment', '').strip()
        if len(comment) < 10:
            raise forms.ValidationError("Please write at least 10 characters describing your experience.")
        return comment


