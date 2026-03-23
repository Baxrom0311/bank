from django.contrib import admin
from django.utils.html import format_html
from .models import Customer


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display    = ('full_name', 'phone', 'email', 'orders_count', 'total_spent_display', 'created_at')
    search_fields   = ('full_name', 'phone', 'email')
    readonly_fields = ('created_at', 'updated_at')
    ordering        = ('full_name',)
    list_per_page   = 25

    fieldsets = (
        ('Shaxsiy ma\'lumotlar', {
            'fields': ('full_name', 'phone', 'email')
        }),
        ('Qo\'shimcha', {
            'fields': ('address', 'note', 'created_at', 'updated_at')
        }),
    )

    @admin.display(description='Buyurtmalar')
    def orders_count(self, obj):
        count = obj.orders.count()
        return format_html('<b>{}</b>', count)

    @admin.display(description='Jami xarid', ordering='id')
    def total_spent_display(self, obj):
        amount = obj.total_spent
        if amount > 0:
            return format_html(
                '<span style="color:#1D9E75;font-weight:500">{:,.0f} so\'m</span>',
                amount
            )
        return '—'
