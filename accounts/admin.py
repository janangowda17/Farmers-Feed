from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('Farmers Feed info', {'fields': ('role', 'phone', 'village', 'district')}),
    )
    list_display = ('username', 'role', 'district', 'is_staff')
    list_filter = ('role', 'district')