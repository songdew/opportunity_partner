from django.contrib.auth.forms import UserCreationForm, UserChangeForm

from .models import User as PartnerUser


class CustomUserCreationForm(UserCreationForm):
    class Meta(UserCreationForm):
        model = PartnerUser
        fields = ("email",)


class CustomUserChangeForm(UserChangeForm):
    class Meta:
        model = PartnerUser
        fields = ("email",)