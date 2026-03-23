from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model           = OrderItem
    extra           = 0
    can_delete      = False
    readonly_fields = ('product', 'quantity', 'unit_price', 'subtotal_display')
    fields          = ('product', 'quantity', 'unit_price', 'subtotal_display')

    @admin.display(description='Yig\'indi')
    def subtotal_display(self, obj):
        if obj.pk:
            return format_html('<b>{:,.0f} so\'m</b>', obj.subtotal)
        return '—'


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display    = (
        'order_id', 'customer_link', 'status_badge',
        'payment_badge', 'total_display', 'created_by', 'created_at'
    )
    list_filter     = ('status', 'payment_status', 'created_at')
    search_fields   = ('customer__full_name', 'customer__phone', 'id')
    readonly_fields = ('total_amount', 'created_by', 'created_at', 'updated_at')
    inlines         = [OrderItemInline]
    ordering        = ('-created_at',)
    list_per_page   = 25
    date_hierarchy  = 'created_at'

    fieldsets = (
        ('Buyurtma ma\'lumotlari', {
            'fields': ('customer', 'created_by', 'note')
        }),
        ('Holat', {
            'fields': ('status', 'payment_status', 'total_amount')
        }),
        ('Vaqt', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def has_add_permission(self, request):
        return False

    def get_readonly_fields(self, request, obj=None):
        readonly_fields = list(super().get_readonly_fields(request, obj))
        if obj:
            readonly_fields.append('customer')
        return tuple(readonly_fields)

    def save_model(self, request, obj, form, change):
        if not change:
            return

        order = Order.objects.get(pk=obj.pk)
        order.transition(
            status=obj.status,
            payment_status=obj.payment_status,
            note=obj.note,
        )

    @admin.display(description='# Raqam', ordering='id')
    def order_id(self, obj):
        return format_html('<b>#{}</b>', obj.id)

    @admin.display(description='Mijoz', ordering='customer__full_name')
    def customer_link(self, obj):
        url = reverse('admin:customers_customer_change', args=[obj.customer.id])
        return format_html('<a href="{}">{}</a>', url, obj.customer.full_name)

    @admin.display(description='Holati', ordering='status')
    def status_badge(self, obj):
        styles = {
            'new':        ('#185FA5', '#E6F1FB'),
            'processing': ('#854F0B', '#FAEEDA'),
            'completed':  ('#3B6D11', '#EAF3DE'),
            'cancelled':  ('#A32D2D', '#FCEBEB'),
        }
        fg, bg = styles.get(obj.status, ('#333', '#eee'))
        return format_html(
            '<span style="background:{};color:{};padding:2px 10px;'
            'border-radius:12px;font-size:11px;font-weight:500">{}</span>',
            bg, fg, obj.get_status_display()
        )

    @admin.display(description='To\'lov', ordering='payment_status')
    def payment_badge(self, obj):
        styles = {
            'unpaid':  ('#A32D2D', '#FCEBEB'),
            'partial': ('#854F0B', '#FAEEDA'),
            'paid':    ('#3B6D11', '#EAF3DE'),
        }
        fg, bg = styles.get(obj.payment_status, ('#333', '#eee'))
        return format_html(
            '<span style="background:{};color:{};padding:2px 10px;'
            'border-radius:12px;font-size:11px;font-weight:500">{}</span>',
            bg, fg, obj.get_payment_status_display()
        )

    @admin.display(description='Jami summa', ordering='total_amount')
    def total_display(self, obj):
        return format_html(
            '<span style="font-weight:500;color:#1D9E75">{:,.0f} so\'m</span>',
            obj.total_amount
        )


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display  = ('order', 'product', 'quantity', 'unit_price', 'subtotal')
    list_filter   = ('order__status',)
    search_fields = ('product__name', 'order__customer__full_name')
    readonly_fields = ('order', 'product', 'quantity', 'subtotal', 'unit_price')
    list_per_page = 30

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
