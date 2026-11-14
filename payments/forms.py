import re

from django import forms

from .models import Order


class CheckoutForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ["bkash_number", "trx_id"]
        labels = {"bkash_number": "Your bKash number", "trx_id": "Transaction ID (TrxID)"}
        widgets = {
            "bkash_number": forms.TextInput(attrs={"placeholder": "01XXXXXXXXX", "inputmode": "tel"}),
            "trx_id": forms.TextInput(attrs={"placeholder": "e.g. 9A7B6C5D4E", "autocapitalize": "characters"}),
        }

    def clean_bkash_number(self):
        number = re.sub(r"[\s-]", "", self.cleaned_data["bkash_number"])
        if number.startswith("+88"):
            number = number[3:]
        if not re.fullmatch(r"01[3-9]\d{8}", number):
            raise forms.ValidationError("Enter a valid 11-digit Bangladeshi mobile number, like 017XXXXXXXX.")
        return number

    def clean_trx_id(self):
        trx = self.cleaned_data["trx_id"].strip().upper()
        if not re.fullmatch(r"[A-Z0-9]{8,12}", trx):
            raise forms.ValidationError("A bKash TrxID is 8–12 letters and numbers. Check the SMS from bKash.")
        if Order.objects.filter(trx_id=trx).exists():
            raise forms.ValidationError("This TrxID has already been submitted.")
        return trx
