from django import forms
from .models import SolarCalculation

class SolarCalculationForm(forms.ModelForm):
    """
    Form for manual entry of building energy details and rooftop parameters.
    """
    class Meta:
        model = SolarCalculation
        fields = [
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
                'step': '10',
                'min': '100',
                'id': 'id_monthly_bill_amount'
            }),
            'monthly_consumption_kwh': forms.NumberInput(attrs={
                'class': 'form-control form-input-lg',
                'placeholder': 'e.g. 520',
                'step': '1',
                'min': '20',
                'id': 'id_monthly_consumption_kwh'
            }),
            'roof_area_sqft': forms.NumberInput(attrs={
                'class': 'form-control form-input-lg',
                'placeholder': 'e.g. 950',
                'step': '10',
                'min': '80',
                'id': 'id_roof_area_sqft'
            }),
            'sunlight_hours': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '5.2',
                'step': '0.1',
                'min': '2.0',
                'max': '8.0',
                'id': 'id_sunlight_hours'
            }),
            'connection_type': forms.Select(attrs={
                'class': 'form-select form-input-lg',
                'id': 'id_connection_type'
            }),
            'occupants_count': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'max': '50',
                'id': 'id_occupants_count'
            }),
            'heavy_appliances_count': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0',
                'max': '20',
                'id': 'id_heavy_appliances_count'
            }),
            'bill_document': forms.FileInput(attrs={
                'class': 'form-control',
                'id': 'id_bill_document',
                'accept': '.pdf,.png,.jpg,.jpeg'
            })
        }


class BillUploadForm(forms.Form):
    """
    Dedicated quick-upload form for parsing bill PDFs or scans.
    """
    bill_file = forms.FileField(
        required=True,
        widget=forms.FileInput(attrs={
            'class': 'form-control bill-drop-input',
            'id': 'quick_bill_file',
            'accept': '.pdf,.png,.jpg,.jpeg'
        })
    )
