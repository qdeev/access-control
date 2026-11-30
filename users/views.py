from django.contrib.auth import login
from django.contrib.auth.views import LoginView
from django.shortcuts import render, redirect
from django.views.decorators.http import require_http_methods
from .forms import RegisterForm, LoginForm

class SignInView(LoginView):
    template_name = "users/login.html"
    authentication_form = LoginForm

@require_http_methods(["GET", "POST"])
def register(request):
    form = RegisterForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user, backend="django.contrib.auth.backends.ModelBackend")
        return redirect("my_requests")
    return render(request, "users/register.html", {"form": form})
