from django import forms
from django.contrib.auth.models import User
from .models import UserProfile

class RegisterForm(forms.ModelForm):

    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = UserProfile
        fields = [
            "first_name",
            "second_name",
            "last_name",
            "mothers_name",
            "mothers_maiden_name",
            "date_of_birth",
            "city",
            "state",
            "country",
            "phone_number",
        ]