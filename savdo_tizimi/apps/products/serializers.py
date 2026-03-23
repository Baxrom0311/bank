from rest_framework import serializers
from .models import Category, Product


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model  = Category
        fields = '__all__'


class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    unit_display  = serializers.CharField(source='get_unit_display', read_only=True)
    is_in_stock   = serializers.BooleanField(read_only=True)

    class Meta:
        model  = Product
        fields = [
            'id', 'category', 'category_name', 'name', 'sku',
            'description', 'price', 'stock', 'unit', 'unit_display',
            'is_active', 'is_in_stock', 'created_at', 'updated_at',
        ]
        read_only_fields = ['created_at', 'updated_at']
