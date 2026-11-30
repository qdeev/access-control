from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User

class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True, label="Электронная почта")
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")

class LoginForm(AuthenticationForm):
    error_messages = {
        "invalid_login": "Неверные учётные данные.",
        "inactive": "Неверные учётные данные.",
    }
