from django.conf import settings
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import Http404
from django.shortcuts import render, redirect
from users.models import UserProfile


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard:index')

    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]

        user = authenticate(request, username=username, password=password)

        if user and (not settings.PORTFOLIO_DEMO or user.is_staff):
            login(request, user)
            return redirect("dashboard:index")
        else:
            messages.error(request, "Invalid username or password")

    return render(request, "login/login.html", {"public_registration": not settings.PORTFOLIO_DEMO})


def register_view(request):
    if settings.PORTFOLIO_DEMO:
        raise Http404
    if request.user.is_authenticated:
        return redirect('dashboard:index')

    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        firstname = request.POST.get("firstname")
        lastname = request.POST.get("lastname")
        contact = request.POST.get("contact")
        password = request.POST.get("password")
        password2 = request.POST.get("confirm-password")

        if password != password2:
            messages.error(request, "Passwords do not match.")
            return redirect("register")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken.")
            return redirect("register")

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=firstname,
            last_name=lastname,
            is_active=True
        )
        UserProfile.objects.create(
            user=user,
            contact=contact,
            role="user",        # default
            status=True         # default
        )
        login(request, user)
        return redirect("dashboard:index")

    return render(request, "register/register.html")


def logout_view(request):
    logout(request)
    return redirect("login")


def index(request):
    return render(request, "home/index.html", {"public_registration": not settings.PORTFOLIO_DEMO})
