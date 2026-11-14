from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import User


class SignupForm(UserCreationForm):
    first_name = forms.CharField(max_length=60, label="First name")
    last_name = forms.CharField(max_length=60, label="Last name", required=False)
    phone = forms.CharField(max_length=20, label="Phone (bKash)", required=False,
                            widget=forms.TextInput(attrs={"placeholder": "01XXXXXXXXX", "inputmode": "tel"}))

    class Meta:
        model = User
        fields = ["first_name", "last_name", "email", "phone"]
        widgets = {"email": forms.EmailInput(attrs={"placeholder": "you@example.com", "autocomplete": "email"})}


class LoginForm(AuthenticationForm):
    username = forms.EmailField(label="Email", widget=forms.EmailInput(
        attrs={"autofocus": True, "placeholder": "you@example.com", "autocomplete": "email"}))


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "phone"]
