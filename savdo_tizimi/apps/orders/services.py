from collections import Counter

from django.db import transaction

from apps.products.models import Product

from .models import Order, OrderItem


def normalize_order_items(items):
    normalized = []
    for item in items:
        product_id = item.get('product_id')
        quantity = item.get('quantity')

        if not product_id:
            raise ValueError("Mahsulot tanlanmagan.")

        try:
            quantity = int(quantity)
        except (TypeError, ValueError) as exc:
            raise ValueError("Miqdor noto'g'ri yuborildi.") from exc

        if quantity < 1:
            raise ValueError("Miqdor kamida 1 bo'lishi kerak.")

        normalized.append({
            'product_id': int(product_id),
            'quantity': quantity,
        })

    if not normalized:
        raise ValueError("Kamida bitta mahsulot qo'shing.")

    duplicates = [
        product_id for product_id, count in Counter(
            item['product_id'] for item in normalized
        ).items() if count > 1
    ]
    if duplicates:
        raise ValueError("Bir buyurtmada bir xil mahsulotni takrorlab bo'lmaydi.")

    return normalized


@transaction.atomic
def create_order(*, customer, created_by, payment_status, note, items):
    if payment_status not in Order.PaymentStatus.values:
        raise ValueError("Noto'g'ri to'lov holati yuborildi.")

    normalized_items = normalize_order_items(items)
    product_ids = [item['product_id'] for item in normalized_items]
    products = Product.objects.filter(pk__in=product_ids, is_active=True)
    products_by_id = {product.pk: product for product in products}

    if len(products_by_id) != len(product_ids):
        raise ValueError("Tanlangan mahsulotlardan biri topilmadi yoki faol emas.")

    for item in normalized_items:
        product = products_by_id[item['product_id']]
        if product.stock < item['quantity']:
            raise ValueError(
                f"'{product.name}' mahsulotidan yetarli qoldiq yo'q. "
                f"Mavjud: {product.stock}, so'ralgan: {item['quantity']}"
            )

    order = Order.objects.create(
        customer=customer,
        created_by=created_by,
        payment_status=payment_status,
        note=note,
    )

    for item in normalized_items:
        product = products_by_id[item['product_id']]
        product.reduce_stock(item['quantity'])
        OrderItem.objects.create(
            order=order,
            product=product,
            quantity=item['quantity'],
            unit_price=product.price,
        )

    order.refresh_from_db()
    return order
