from rest_framework import serializers
from .models import Customer


class CustomerSerializer(serializers.ModelSerializer):
    total_orders = serializers.IntegerField(read_only=True)
    total_spent  = serializers.DecimalField(max_digits=14, decimal_places=2, read_only=True)

    class Meta:
        model  = Customer
        fields = [
            'id', 'full_name', 'phone', 'email', 'address',
            'note', 'total_orders', 'total_spent', 'created_at', 'updated_at',
        ]
        read_only_fields = ['created_at', 'updated_at']
