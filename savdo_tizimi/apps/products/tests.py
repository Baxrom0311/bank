from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from apps.products.models import Category, Product


User = get_user_model()


class ProductApiHtmlTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name='Ichimliklar')
        self.product = Product.objects.create(
            category=self.category,
            name='Ajoyib suv',
            sku='SUV-001',
            price='3500.00',
            stock=12,
        )
        self.user = User.objects.create_user(
            username='seller',
            password='seller123',
            role=User.Role.SELLER,
        )

    def test_products_api_renders_cards_for_html_requests(self):
        client = Client()
        self.assertTrue(client.login(username='seller', password='seller123'))

        response = client.get('/api/products/', HTTP_ACCEPT='text/html')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'API Mahsulotlar')
        self.assertContains(response, 'product-card')
        self.assertContains(response, self.product.name)

    def test_products_api_still_returns_json(self):
        client = Client()
        self.assertTrue(client.login(username='seller', password='seller123'))

        response = client.get('/api/products/', HTTP_ACCEPT='application/json')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['results'][0]['sku'], self.product.sku)

    def test_web_products_page_renders_catalog_cards(self):
        client = Client()
        self.assertTrue(client.login(username='seller', password='seller123'))

        response = client.get('/products/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Mahsulot katalogi')
        self.assertContains(response, 'product-card')
        self.assertContains(response, self.product.name)

    def test_web_route_names_are_not_shadowed_by_api_routes(self):
        self.assertEqual(reverse('product-list'), '/products/')
        self.assertEqual(reverse('customer-list'), '/customers/')
        self.assertEqual(reverse('order-list'), '/orders/')
