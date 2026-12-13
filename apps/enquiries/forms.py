from django import forms
from django.db import transaction
from apps.customers.models import Customer
from apps.website.models import ServiceCategory
from .models import Enquiry

class PublicEnquiryForm(forms.Form):
    name = forms.CharField(max_length=150, widget=forms.TextInput(attrs={"placeholder": "Your name"}))
    company_name = forms.CharField(max_length=200, required=False, widget=forms.TextInput(attrs={"placeholder": "Company name"}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={"placeholder": "Email address"}))
    phone = forms.CharField(max_length=25, widget=forms.TextInput(attrs={"placeholder": "Mobile number"}))
    subject = forms.CharField(max_length=200, widget=forms.TextInput(attrs={"placeholder": "Enquiry subject"}))
    service = forms.ModelChoiceField(queryset=ServiceCategory.objects.filter(is_active=True), required=False)
    description = forms.CharField(widget=forms.Textarea(attrs={"rows": 4, "placeholder": "Tell us about your requirement"}))
    consent = forms.BooleanField(required=True, label="I agree to be contacted regarding this enquiry.")

    @transaction.atomic
    def save(self):
        customer, created = Customer.objects.get_or_create(
            email=self.cleaned_data["email"].strip().lower(),
            defaults={
                "customer_code": self._new_customer_code(),
                "company_name": self.cleaned_data["company_name"],
                "phone": self.cleaned_data["phone"],
            }
        )
        if not customer.phone:
            customer.phone = self.cleaned_data["phone"]
            customer.save(update_fields=["phone"])
        enquiry = Enquiry.objects.create(
            customer=customer,
            subject=self.cleaned_data["subject"],
            service=self.cleaned_data.get("service"),
            description=self.cleaned_data["description"],
            source="WEBSITE",
        )
        return enquiry

    @staticmethod
    def _new_customer_code():
        from uuid import uuid4
        return "CUS-" + uuid4().hex[:10].upper()
