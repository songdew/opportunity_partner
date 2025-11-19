from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import Group

from Opportunities.models import Opportunity, OpportunityApplied, OpportunityAppliedTracks, OpportunityAppliedVideos, UserSong, UserVideo, User
from .forms import CustomUserChangeForm, CustomUserCreationForm
# from .models import PartnerUser
from .models import User as PartnerUser


super_admin_site = admin.AdminSite(name='super_admin')


class PartnerUserAdmin(UserAdmin):
    add_form = CustomUserCreationForm
    form = CustomUserChangeForm
    model = PartnerUser
    list_display = ["email", "is_partner", "is_staff", "is_partner"]
    fieldsets = (
        (None, {"fields": ("name", "email", "password")}),
        ('Permissions', {'fields': ('is_staff', 'is_superuser', 'is_partner', 'groups', 'user_permissions')}),
    )
    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": (
                "name", "email", "password1", "password2", "is_partner",  "is_staff",
                "is_active", "is_superuser", "groups", "user_permissions"
            )}
        ),
    )
    search_fields = ["email"]
    ordering = ["email"]


super_admin_site.register(PartnerUser, PartnerUserAdmin)
super_admin_site.register(Opportunity)
super_admin_site.register(OpportunityApplied)
super_admin_site.register(OpportunityAppliedTracks)
super_admin_site.register(OpportunityAppliedVideos)
super_admin_site.register(UserSong)
super_admin_site.register(UserVideo)
super_admin_site.register(Group)
