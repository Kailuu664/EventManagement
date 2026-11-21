from django import forms
from django.contrib.auth.models import User
from .models import UserProfile


class UserForm(forms.ModelForm):
    password = forms.CharField(
        required=False, widget=forms.PasswordInput(render_value=True))

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name',
                  'email', 'is_active', 'is_staff']


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['phone', 'role', 'avatar', 'bio']
