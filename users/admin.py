from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ("username", "email", "registered_at", "is_staff")
    readonly_fields = ("registered_at",)
    fieldsets = UserAdmin.fieldsets + (("Дополнительно", {"fields": ("registered_at",)}),)
