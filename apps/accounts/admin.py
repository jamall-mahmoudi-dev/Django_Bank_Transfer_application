from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User
from django.utils.translation import gettext_lazy as _


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = (
        'username', 'phone_number', 'card_number', 'balance',
        'is_staff', 'is_active',
    )
    search_fields = ('username', 'phone_number', 'national_code', 'card_number', 'email')

    fieldsets = BaseUserAdmin.fieldsets + (
        (_('اطلاعات بانکی'), {'fields': ('phone_number', 'national_code', 'card_number', 'balance')}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        (_('اطلاعات بانکی'), {'fields': ('phone_number', 'national_code', 'card_number')}),
    )
    readonly_fields = (
        'card_number',
        'balance',
        'national_code',
    )