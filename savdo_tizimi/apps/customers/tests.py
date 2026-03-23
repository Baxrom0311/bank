from django.contrib.auth import get_user_model
from django.test import Client, TestCase

from apps.customers.models import Customer
from apps.orders.models import Order


User = get_user_model()


class CustomerWebTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='seller',
            password='seller123',
            role=User.Role.SELLER,
        )
        self.customer_with_sales = Customer.objects.create(
            full_name='Ali Valiyev',
            phone='+998900000001',
        )
        self.customer_without_sales = Customer.objects.create(
            full_name='Vali Aliyev',
            phone='+998900000002',
        )
        Order.objects.create(
            customer=self.customer_with_sales,
            created_by=self.user,
            status=Order.Status.COMPLETED,
            payment_status=Order.PaymentStatus.PAID,
            total_amount='125000.00',
        )

    def test_customer_list_renders_when_some_customers_have_no_completed_orders(self):
        client = Client()
        self.assertTrue(client.login(username='seller', password='seller123'))

        response = client.get('/customers/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.customer_with_sales.full_name)
        self.assertContains(response, self.customer_without_sales.full_name)
