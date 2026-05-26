from django.contrib.auth import views as auth_views, login
from django.shortcuts import render, redirect
from django.views import View
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.mixins import LoginRequiredMixin


class LoginView(auth_views.LoginView):
    template_name = "users/login.html"


class LogoutView(auth_views.LogoutView):
    next_page = "/"


class RegisterView(View):
    template_name = "users/register.html"

    def get(self, request):
        form = UserCreationForm()
        return render(request, "users/register.html", {"form": form})

    def post(self, request):
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("/")
        return render(request, "users/register.html", {"form": form})


class ProfileView(LoginRequiredMixin, View):
    template_name = "users/profile.html"

    def get(self, request):
        return render(request, self.template_name, {"user": request.user})

    def post(self, request):
        user = request.user
        tg_id = request.POST.get("telegram_id", "").strip()
        if tg_id:
            user.telegram_id = int(tg_id)
        user.telegram_notifications = request.POST.get("telegram_notifications") == "on"
        user.save()
        return redirect("profile")
