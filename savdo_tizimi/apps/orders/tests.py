from django.contrib.auth import get_user_model
from django.test import Client, TestCase

from rest_framework.test import APIClient

from apps.customers.models import Customer
from apps.orders.models import Order
from apps.orders.services import create_order
from apps.products.models import Category, Product


User = get_user_model()


class OrderFlowTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name='Test category')
        self.customer = Customer.objects.create(full_name='Ali Valiyev', phone='+998900000001')
        self.product = Product.objects.create(
            category=self.category,
            name='Test product',
            sku='SKU-001',
            price='10000.00',
            stock=10,
        )
        self.seller = User.objects.create_user(
            username='seller',
            password='seller123',
            role=User.Role.SELLER,
        )
        self.viewer = User.objects.create_user(
            username='viewer',
            password='viewer123',
            role=User.Role.VIEWER,
        )

    def test_api_create_order_reduces_stock_and_sets_total(self):
        client = APIClient()
        client.force_authenticate(self.seller)

        response = client.post('/api/orders/', {
            'customer': self.customer.pk,
            'payment_status': Order.PaymentStatus.UNPAID,
            'items': [
                {'product': self.product.pk, 'quantity': 3},
            ],
        }, format='json')

        self.assertEqual(response.status_code, 201)
        self.product.refresh_from_db()
        order = Order.objects.get(pk=response.data['id'])
        self.assertEqual(self.product.stock, 7)
        self.assertEqual(order.total_amount, self.product.price * 3)

    def test_api_create_order_rejects_duplicate_products(self):
        client = APIClient()
        client.force_authenticate(self.seller)

        response = client.post('/api/orders/', {
            'customer': self.customer.pk,
            'payment_status': Order.PaymentStatus.UNPAID,
            'items': [
                {'product': self.product.pk, 'quantity': 1},
                {'product': self.product.pk, 'quantity': 2},
            ],
        }, format='json')

        self.assertEqual(response.status_code, 400)
        self.assertIn("takrorlab bo'lmaydi", str(response.data))

    def test_web_cancel_returns_stock_and_blocks_reopen(self):
        order = create_order(
            customer=self.customer,
            created_by=self.seller,
            payment_status=Order.PaymentStatus.UNPAID,
            note='',
            items=[{'product_id': self.product.pk, 'quantity': 4}],
        )
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 6)

        client = Client()
        self.assertTrue(client.login(username='seller', password='seller123'))

        response = client.post(f'/orders/{order.pk}/status/', {
            'status': Order.Status.CANCELLED,
            'payment_status': Order.PaymentStatus.UNPAID,
        })

        self.assertEqual(response.status_code, 302)
        order.refresh_from_db()
        self.product.refresh_from_db()
        self.assertEqual(order.status, Order.Status.CANCELLED)
        self.assertEqual(self.product.stock, 10)

        client.post(f'/orders/{order.pk}/status/', {
            'status': Order.Status.PROCESSING,
            'payment_status': Order.PaymentStatus.UNPAID,
        })
        order.refresh_from_db()
        self.assertEqual(order.status, Order.Status.CANCELLED)

    def test_viewer_cannot_create_order_or_product_via_api(self):
        client = APIClient()
        client.force_authenticate(self.viewer)

        order_response = client.post('/api/orders/', {
            'customer': self.customer.pk,
            'payment_status': Order.PaymentStatus.UNPAID,
            'items': [{'product': self.product.pk, 'quantity': 1}],
        }, format='json')
        product_response = client.post('/api/products/', {
            'category': self.category.pk,
            'name': 'Blocked product',
            'sku': 'SKU-002',
            'price': '1.00',
            'stock': 1,
            'unit': 'dona',
            'is_active': True,
        }, format='json')

        self.assertEqual(order_response.status_code, 403)
        self.assertEqual(product_response.status_code, 403)
