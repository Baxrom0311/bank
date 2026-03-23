from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.html import format_html
from .models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display   = ('username', 'full_name_display', 'email', 'role_badge', 'is_active', 'date_joined')
    list_filter    = ('role', 'is_active', 'is_staff')
    search_fields  = ('username', 'first_name', 'last_name', 'email', 'phone')
    ordering       = ('-date_joined',)
    list_per_page  = 25

    fieldsets = UserAdmin.fieldsets + (
        ('Qo\'shimcha ma\'lumotlar', {
            'fields': ('role', 'phone'),
        }),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Qo\'shimcha', {
            'fields': ('first_name', 'last_name', 'email', 'role', 'phone'),
        }),
    )

    @admin.display(description='Ismi', ordering='first_name')
    def full_name_display(self, obj):
        name = obj.get_full_name()
        return name if name.strip() else '—'

    @admin.display(description='Rol')
    def role_badge(self, obj):
        colors = {
            'admin':  ('#7B68EE', '#fff'),
            'seller': ('#1D9E75', '#fff'),
            'viewer': ('#888780', '#fff'),
        }
        bg, fg = colors.get(obj.role, ('#ccc', '#000'))
        return format_html(
            '<span style="background:{};color:{};padding:2px 10px;'
            'border-radius:12px;font-size:11px;font-weight:500">{}</span>',
            bg, fg, obj.get_role_display()
        )
