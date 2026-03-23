from rest_framework import serializers
from .models import Order, OrderItem
from apps.products.models import Product
from .services import create_order


class OrderItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)

    class Meta:
        model  = OrderItem
        fields = ['id', 'product', 'product_name', 'quantity', 'unit_price', 'subtotal']
        read_only_fields = ['unit_price', 'subtotal']


class OrderItemCreateSerializer(serializers.Serializer):
    """Yangi buyurtma yaratishda faqat product va quantity kerak."""
    product  = serializers.PrimaryKeyRelatedField(queryset=Product.objects.filter(is_active=True))
    quantity = serializers.IntegerField(min_value=1)


class OrderSerializer(serializers.ModelSerializer):
    items             = OrderItemSerializer(many=True, read_only=True)
    customer_name     = serializers.CharField(source='customer.full_name', read_only=True)
    status_display    = serializers.CharField(source='get_status_display', read_only=True)
    payment_display   = serializers.CharField(source='get_payment_status_display', read_only=True)
    created_by_name   = serializers.CharField(source='created_by.get_full_name', read_only=True)

    class Meta:
        model  = Order
        fields = [
            'id', 'customer', 'customer_name', 'created_by', 'created_by_name',
            'status', 'status_display', 'payment_status', 'payment_display',
            'total_amount', 'note', 'items', 'created_at', 'updated_at',
        ]
        read_only_fields = ['total_amount', 'created_by', 'created_at', 'updated_at']


class OrderCreateSerializer(serializers.ModelSerializer):
    """
    Yangi buyurtma yaratish uchun serializer.
    items — ro'yxat: [{"product": 1, "quantity": 3}, ...]
    Atomic transaction ishlatiladi: barcha saqlash yoki hech biri.
    """
    items = OrderItemCreateSerializer(many=True, write_only=True)

    class Meta:
        model  = Order
        fields = ['customer', 'payment_status', 'note', 'items']

    def validate_items(self, items):
        if not items:
            raise serializers.ValidationError("Kamida bitta mahsulot qo'shing.")
        product_ids = [item['product'].pk for item in items]
        if len(product_ids) != len(set(product_ids)):
            raise serializers.ValidationError("Bir buyurtmada bir xil mahsulotni takrorlab bo'lmaydi.")
        return items

    def validate(self, data):
        """Har bir mahsulot uchun qoldiqni tekshiramiz."""
        for item_data in data.get('items', []):
            product  = item_data['product']
            quantity = item_data['quantity']
            if product.stock < quantity:
                raise serializers.ValidationError(
                    f"'{product.name}' mahsulotidan yetarli qoldiq yo'q. "
                    f"Mavjud: {product.stock}, so'ralgan: {quantity}"
                )
        return data

    def create(self, validated_data):
        items_data   = validated_data.pop('items')
        request_user = self.context['request'].user

        try:
            return create_order(
                customer=validated_data['customer'],
                created_by=request_user,
                payment_status=validated_data.get('payment_status', Order.PaymentStatus.UNPAID),
                note=validated_data.get('note', ''),
                items=[
                    {'product_id': item['product'].pk, 'quantity': item['quantity']}
                    for item in items_data
                ],
            )
        except ValueError as exc:
            raise serializers.ValidationError({'items': [str(exc)]}) from exc


class OrderStatusUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Order
        fields = ['status', 'payment_status', 'note']
