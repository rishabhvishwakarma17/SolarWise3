import re
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

# Registration form - validation aur password check ke saath
class UserRegistrationForm(forms.ModelForm):
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Create strong password (min 8 characters)',
            'required': 'required'
        }),
        help_text="Password must be at least 8 characters long with letters and numbers."
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirm your password',
            'required': 'required'
        })
    )
    phone = forms.CharField(
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '+91 98765 43210 (Optional)'
        })
    )
    city = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'City / Location (Optional)'
        })
    )

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Choose unique username'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First Name'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last Name'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'email@example.com'}),
        }

    def clean_username(self):
        # Username validation: minimum length, valid characters, no purely special characters like '-----'
        username = self.cleaned_data.get('username', '').strip()
        if not username:
            raise forms.ValidationError("Username is required.")
        if len(username) < 3:
            raise forms.ValidationError("Username must be at least 3 characters long.")
        if len(username) > 30:
            raise forms.ValidationError("Username cannot exceed 30 characters.")
        
        # Check: pure symbols (like '-----', '___', '...') allow nahi karenge
        if not re.search(r'[a-zA-Z0-9]', username):
            raise forms.ValidationError("Username must contain at least one letter or number.")
        
        # Only allow letters, numbers, dots, underscores, and hyphens
        if not re.match(r'^[a-zA-Z0-9_.-]+$', username):
            raise forms.ValidationError("Username can only contain letters, numbers, underscores, dots, and hyphens.")
        
        # Duplicate check (case-insensitive)
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError("A user with that username already exists.")
        return username

    def clean_email(self):
        # Email duplicate check
        email = self.cleaned_data.get('email', '').strip().lower()
        if not email:
            raise forms.ValidationError("Email address is required.")
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email address already exists.")
        return email

    def clean_phone(self):
        # Phone number validation: digits only, proper length, reject alphabets and special chars
        phone = self.cleaned_data.get('phone', '')
        if phone:
            phone = phone.strip()
            # Clean common formatting like spaces, dashes, brackets
            cleaned = re.sub(r'[\s\-\(\)]', '', phone)
            
            # Check for invalid characters like letters
            if re.search(r'[a-zA-Z]', phone):
                raise forms.ValidationError("Phone number cannot contain letters. Please enter digits only.")
            
            # Remove country code prefix +91 or + for length check
            digits_only = re.sub(r'^\+91', '', cleaned)
            digits_only = re.sub(r'^\+', '', digits_only)
            
            if not digits_only.isdigit() or len(digits_only) < 10 or len(digits_only) > 15:
                raise forms.ValidationError("Please enter a valid phone number (at least 10 digits).")
            return phone
        return phone

    def clean_password(self):
        # Password strength validation: minimum 8 characters, cannot be purely numeric (like '123')
        password = self.cleaned_data.get('password')
        if password:
            if len(password) < 8:
                raise forms.ValidationError("Password must be at least 8 characters long.")
            if password.isdigit():
                raise forms.ValidationError("Password cannot be entirely numbers (e.g. 123). Please include letters or special characters.")
            try:
                validate_password(password)
            except ValidationError as err:
                raise forms.ValidationError(err.messages)
        return password

    def clean(self):
        # Check both passwords match
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', "Passwords do not match!")
        return cleaned_data


# Login form styling
class UserLoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter username',
            'autofocus': True
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter password'
        })
    )
