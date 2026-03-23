from django.contrib import admin
from django.utils.html import format_html
from django.db.models import Sum
from .models import Category, Product


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display  = ('name', 'product_count', 'description')
    search_fields = ('name',)
    ordering      = ('name',)

    @admin.display(description='Mahsulotlar soni')
    def product_count(self, obj):
        count = obj.products.filter(is_active=True).count()
        return format_html('<b>{}</b>', count)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display   = (
        'name', 'sku', 'category', 'price_display',
        'stock_badge', 'unit', 'is_active'
    )
    list_filter    = ('category', 'unit', 'is_active')
    search_fields  = ('name', 'sku', 'description')
    list_editable  = ('is_active',)
    readonly_fields = ('created_at', 'updated_at')
    ordering       = ('name',)
    list_per_page  = 30

    fieldsets = (
        ('Asosiy ma\'lumotlar', {
            'fields': ('name', 'sku', 'category', 'description')
        }),
        ('Narx va qoldiq', {
            'fields': ('price', 'stock', 'unit')
        }),
        ('Holat', {
            'fields': ('is_active', 'created_at', 'updated_at')
        }),
    )

    @admin.display(description='Narxi', ordering='price')
    def price_display(self, obj):
        return format_html(
            '<span style="font-weight:500">{:,.0f} so\'m</span>',
            obj.price
        )

    @admin.display(description='Qoldiq', ordering='stock')
    def stock_badge(self, obj):
        if obj.stock == 0:
            color, label = '#E24B4A', 'Tugagan'
        elif obj.stock <= 5:
            color, label = '#BA7517', f'{obj.stock} ta (kam)'
        else:
            color, label = '#1D9E75', f'{obj.stock} ta'
        return format_html(
            '<span style="color:{};font-weight:500">{}</span>',
            color, label
        )
