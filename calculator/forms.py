from django import forms
from .models import SolarCalculation
from .india_locations import STATE_CHOICES, INDIA_STATES_AND_DISTRICTS

# User input form - manual energy aur rooftop details fill karne ke liye
class SolarCalculationForm(forms.ModelForm):
    state = forms.ChoiceField(
        choices=STATE_CHOICES,
        widget=forms.Select(attrs={
            'class': 'form-select form-input-lg',
            'id': 'id_state'
        }),
        required=True
    )
    district = forms.CharField(
        widget=forms.Select(attrs={
            'class': 'form-select form-input-lg',
            'id': 'id_district',
            'disabled': 'disabled'
        }, choices=[('', '-- Select State First --')]),
        required=False
    )
    connection_type = forms.ChoiceField(
        choices=[
            ('', '-- Select Connection Type --'),
            ('Residential', 'Residential Home'),
            ('Commercial', 'Commercial / Office Building'),
        ],
        widget=forms.Select(attrs={
            'class': 'form-select form-input-lg',
            'id': 'id_connection_type'
        }),
        required=True
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Check karein agar state selected hai ya form bound hai
        has_state = False
        if self.is_bound and self.data.get('state'):
            has_state = True
        elif not self.is_bound and self.initial.get('state'):
            has_state = True

        if has_state:
            self.fields['district'].widget.attrs.pop('disabled', None)
        else:
            self.fields['district'].widget.attrs['disabled'] = 'disabled'

        # Defaults remove kiye taaki form load hone par inputs blank dikhein (placeholder ke sath)
        if not self.is_bound:
            initial = kwargs.get('initial') or {}
            if 'state' not in initial:
                self.fields['state'].initial = ''
            if 'district' not in initial:
                self.fields['district'].initial = ''
            if 'sunlight_hours' not in initial:
                self.fields['sunlight_hours'].initial = None
            if 'occupants_count' not in initial:
                self.fields['occupants_count'].initial = None
            if 'heavy_appliances_count' not in initial:
                self.fields['heavy_appliances_count'].initial = None
            if 'connection_type' not in initial:
                self.fields['connection_type'].initial = ''

        # Saare energy aur rooftop fields mandatory / required banaye
        self.fields['state'].required = True
        self.fields['district'].required = False
        self.fields['monthly_bill_amount'].required = True
        self.fields['monthly_consumption_kwh'].required = True
        self.fields['roof_area_sqft'].required = True
        self.fields['connection_type'].required = True
        self.fields['sunlight_hours'].required = True
        self.fields['occupants_count'].required = True
        self.fields['heavy_appliances_count'].required = True

    class Meta:
        model = SolarCalculation
        fields = [
            'state',
            'district',
            'monthly_bill_amount',
            'monthly_consumption_kwh',
            'roof_area_sqft',
            'sunlight_hours',
            'connection_type',
            'occupants_count',
            'heavy_appliances_count',
            'bill_document'
        ]
        widgets = {
            'monthly_bill_amount': forms.NumberInput(attrs={
                'class': 'form-control form-input-lg',
                'placeholder': 'e.g. 3500',
                'step': 'any',
                'min': '10',
                'id': 'id_monthly_bill_amount'
            }),
            'monthly_consumption_kwh': forms.NumberInput(attrs={
                'class': 'form-control form-input-lg',
                'placeholder': 'e.g. 520',
                'step': 'any',
                'min': '1',
                'id': 'id_monthly_consumption_kwh'
            }),
            'roof_area_sqft': forms.NumberInput(attrs={
                'class': 'form-control form-input-lg',
                'placeholder': 'e.g. 950',
                'step': 'any',
                'min': '10',
                'id': 'id_roof_area_sqft'
            }),
            'sunlight_hours': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. 5.5',
                'step': '0.1',
                'id': 'id_sunlight_hours'
            }),
            'connection_type': forms.Select(attrs={
                'class': 'form-select form-input-lg',
                'id': 'id_connection_type'
            }),
            'occupants_count': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. 4',
                'min': '1',
                'id': 'id_occupants_count'
            }),
            'heavy_appliances_count': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. 2',
                'min': '0',
                'id': 'id_heavy_appliances_count'
            }),
            'bill_document': forms.FileInput(attrs={
                'class': 'form-control',
                'id': 'id_bill_document',
                'accept': '.pdf,.png,.jpg,.jpeg'
            })
        }

    def clean_connection_type(self):
        conn = self.cleaned_data.get('connection_type')
        if not conn:
            raise forms.ValidationError("Please select your tariff connection type.")
        return conn

    def clean_sunlight_hours(self):
        # Sunlight hours validation: max 8 hours limit aur detailed reason
        hours = self.cleaned_data.get('sunlight_hours')
        if hours is None:
            raise forms.ValidationError("Please enter your daily peak sunlight hours.")
        if hours > 8.0:
            raise forms.ValidationError(
                f"You entered {hours} hours. Daily peak sunshine cannot exceed 8.0 hours/day. "
                "Reason: 'Peak Sun Hours' (PSH) refers to equivalent full solar irradiance at 1,000 W/m², "
                "not total daylight hours. In India, peak sunshine realistically ranges between 4.0 and 6.5 hours/day."
            )
        if hours < 2.5:
            raise forms.ValidationError(
                f"You entered {hours} hours. Daily peak sunlight must be at least 2.5 hours/day for rooftop solar viability."
            )
        return round(hours, 2)

    def clean_occupants_count(self):
        occ = self.cleaned_data.get('occupants_count')
        if occ is None:
            raise forms.ValidationError("Please enter the number of occupants residing in the building.")
        if occ < 1:
            raise forms.ValidationError("Household occupants must be at least 1 person.")
        if occ > 50:
            raise forms.ValidationError("Building occupants count cannot exceed 50 people.")
        return occ

    def clean_heavy_appliances_count(self):
        heavy = self.cleaned_data.get('heavy_appliances_count')
        if heavy is None:
            raise forms.ValidationError("Please enter the count of heavy appliances (enter 0 if none).")
        if heavy < 0:
            raise forms.ValidationError("Heavy appliances count cannot be negative (enter 0 if none).")
        if heavy > 30:
            raise forms.ValidationError("Heavy appliances count cannot exceed 30 units.")
        return heavy

    def clean_roof_area_sqft(self):
        area = self.cleaned_data.get('roof_area_sqft')
        if area is None:
            raise forms.ValidationError("Please enter your usable rooftop area in sq ft.")
        if area < 10:
            raise forms.ValidationError("Rooftop area must be at least 10 sq ft.")
        if area > 100000:
            raise forms.ValidationError("Rooftop area cannot exceed 100,000 sq ft.")
        return area

    def clean_monthly_bill_amount(self):
        bill = self.cleaned_data.get('monthly_bill_amount')
        if bill is None:
            raise forms.ValidationError("Please enter your monthly electricity bill amount.")
        if bill < 10:
            raise forms.ValidationError("Monthly bill amount must be at least ₹10.")
        if bill > 2000000:
            raise forms.ValidationError("Monthly bill amount cannot exceed ₹20,00,000.")
        return bill

    def clean_monthly_consumption_kwh(self):
        kwh = self.cleaned_data.get('monthly_consumption_kwh')
        if kwh is None:
            raise forms.ValidationError("Please enter your monthly electricity consumption in kWh.")
        if kwh < 1:
            raise forms.ValidationError("Monthly consumption must be at least 1 unit (kWh).")
        if kwh > 500000:
            raise forms.ValidationError("Monthly consumption cannot exceed 500,000 units.")
        return kwh


# Quick upload form - PDF ya image bill drop karne ke liye
class BillUploadForm(forms.Form):
    bill_file = forms.FileField(
        required=True,
        widget=forms.FileInput(attrs={
            'class': 'form-control bill-drop-input',
            'id': 'quick_bill_file',
            'accept': '.pdf,.png,.jpg,.jpeg'
        })
    )
