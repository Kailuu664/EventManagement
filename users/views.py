from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.models import User
from django.http import JsonResponse, HttpResponseBadRequest, HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from .models import UserProfile

# Helpers


def can_manage_users(user):
    return user.is_active and user.is_superuser


@user_passes_test(can_manage_users)
def user_index(request):
    """
    List users page with search/filter and stat cards.
    """
    q = request.GET.get("q", "").strip()
    role = request.GET.get("role", "all")
    status = request.GET.get("status", "all")

    users_qs = User.objects.select_related(
        "userprofile").all().order_by("date_joined")

    if q:
        users_qs = users_qs.filter(
            username__icontains=q
        ) | users_qs.filter(email__icontains=q) | users_qs.filter(first_name__icontains=q) | users_qs.filter(last_name__icontains=q)

    if role != "all":
        users_qs = users_qs.filter(userprofile__role=role)

    if status != "all":
        val = True if status == "active" else False
        users_qs = users_qs.filter(userprofile__status=val)

    # Stats
    total_users = User.objects.count()
    admins = UserProfile.objects.filter(role="admin").count()
    organizers = UserProfile.objects.filter(role="organizer").count()
    attendees = UserProfile.objects.filter(role="user").count()
    active = UserProfile.objects.filter(status=True).count()

    context = {
        "users": users_qs,
        "stats": {
            "total": total_users,
            "admins": admins,
            "organizers": organizers,
            "attendees": attendees,
            "active": active,
        },
        "roles": UserProfile.ROLE_CHOICES,
        "query": q,
        "filter_role": role,
        "filter_status": status,
    }
    return render(request, "users/users.html", context)


@user_passes_test(can_manage_users)
@require_POST
def create_user(request):
    username = request.POST.get("username", "").strip()
    email = request.POST.get("email", "").strip()
    first_name = request.POST.get("first_name", "").strip()
    last_name = request.POST.get("last_name", "").strip()
    password = request.POST.get("password", "")
    confirm = request.POST.get("confirm_password", "")
    role = request.POST.get("role", "attendee")
    contact = request.POST.get("contact", "")

    # FIX: checkbox handling
    status = True if request.POST.get("status") == "on" else False

    if password != confirm:
        messages.error(request, "Passwords do not match.")
        return redirect("users:index")

    if not username or not email:
        messages.error(request, "Username and email are required.")
        return redirect("users:index")

    if User.objects.filter(username=username).exists():
        messages.error(request, "Username already exists.")
        return redirect("users:index")

    user = User.objects.create_user(
        username=username,
        email=email,
        password=password if password else None,
        first_name=first_name,
        last_name=last_name,
    )

    profile = UserProfile.objects.create(
        user=user,
        role=role,
        contact=contact,
        status=status,
    )

    profile.save()

    messages.success(request, f"User {username} created successfully.")
    return redirect("users:index")


@user_passes_test(can_manage_users)
def get_user_json(request, user_id):
    """
    Return JSON of a user's editable fields - used to populate the edit modal.
    """
    user = get_object_or_404(User, pk=user_id)
    try:
        profile = user.userprofile
    except UserProfile.DoesNotExist:
        profile = None

    # Prevent exposing sensitive values like password.
    return JsonResponse({
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "role": profile.role if profile else "attendee",
        "contact": profile.contact if profile else "",
        "status": profile.status if profile else True,
    })


@user_passes_test(can_manage_users)
@require_POST
def edit_user(request, user_id):
    user = get_object_or_404(User, pk=user_id)

    username = request.POST.get("username", "").strip()
    email = request.POST.get("email", "").strip()
    first_name = request.POST.get("first_name", "").strip()
    last_name = request.POST.get("last_name", "").strip()
    role = request.POST.get("role", "attendee")
    contact = request.POST.get("contact", "")
    password = request.POST.get("password", "")
    confirm = request.POST.get("confirm_password", "")

    # FIX: checkbox handling
    status = True if request.POST.get("status") == "on" else False

    if password and password != confirm:
        messages.error(request, "Passwords do not match.")
        return redirect("users:index")

    # Save user
    user.username = username
    user.email = email
    user.first_name = first_name
    user.last_name = last_name
    if password:
        user.set_password(password)
    user.save()

    profile = user.userprofile
    profile.role = role
    profile.contact = contact
    profile.status = status
    profile.save()

    messages.success(request, "User updated successfully.")
    return redirect("users:index")


@user_passes_test(can_manage_users)
@require_POST
def delete_user(request, user_id):
    """
    Delete user handler. Confirm and then delete. Disallow deleting self.
    """
    target = get_object_or_404(User, pk=user_id)

    if request.user.pk == target.pk:
        messages.error(request, "You cannot delete your own account.")
        return redirect(reverse("users:index"))

    # Here you can add checks: don't delete superuser unless allowed, cascade relations handled by DB.
    target.delete()
    messages.success(request, f"User {target.username} deleted.")
    return redirect(reverse("users:index"))
