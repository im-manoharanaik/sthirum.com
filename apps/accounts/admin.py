from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Team

@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("Business details", {"fields": ("phone", "designation", "department", "team")}),)
    add_fieldsets = UserAdmin.add_fieldsets + (("Business details", {"fields": ("phone", "designation", "department", "team")}),)

admin.site.register(Team)
