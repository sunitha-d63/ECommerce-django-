from django import forms
from .models import Order
import re

class CheckoutForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['name', 'email', 'phone', 'address', 'city', 'state', 'zip_code']
        widgets = {
            'address': forms.Textarea(attrs={'rows': 3}),
        }

    # Name validation
    def clean_name(self):
        name = self.cleaned_data.get('name')
        if not re.match(r'^[A-Za-z ]+$', name):
            raise forms.ValidationError("Name can only contain letters and spaces.")
        return name

    # Email validation is automatic with EmailField
    # But we can enforce domain rules if needed
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if not email:
            raise forms.ValidationError("Email is required.")
        return email

    # Phone validation
    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if not re.match(r'^\d{10}$', phone):
            raise forms.ValidationError("Phone number must be 10 digits.")
        return phone

    # Address validation
    def clean_address(self):
        address = self.cleaned_data.get('address')
        if not address or len(address) < 5:
            raise forms.ValidationError("Please enter a valid address.")
        return address

    # City validation
    def clean_city(self):
        city = self.cleaned_data.get('city')
        if not re.match(r'^[A-Za-z ]+$', city):
            raise forms.ValidationError("City can only contain letters and spaces.")
        return city

    # State validation
    def clean_state(self):
        state = self.cleaned_data.get('state')
        if not re.match(r'^[A-Za-z ]+$', state):
            raise forms.ValidationError("State can only contain letters and spaces.")
        return state

    # Zip code validation
    def clean_zip_code(self):
        zip_code = self.cleaned_data.get('zip_code')
        if not re.match(r'^\d{5,6}$', zip_code):
            raise forms.ValidationError("Zip code must be 5 or 6 digits.")
        return zip_code
