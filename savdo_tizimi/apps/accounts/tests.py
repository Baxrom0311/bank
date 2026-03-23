from django.contrib.auth import get_user_model
from django.test import Client, TestCase


User = get_user_model()


class SidebarRoleTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            username='admin_role',
            password='admin123',
            role=User.Role.ADMIN,
        )
        self.seller = User.objects.create_user(
            username='seller_role',
            password='seller123',
            role=User.Role.SELLER,
        )
        self.viewer = User.objects.create_user(
            username='viewer_role',
            password='viewer123',
            role=User.Role.VIEWER,
        )

    def test_admin_sidebar_shows_admin_panel(self):
        client = Client()
        self.assertTrue(client.login(username='admin_role', password='admin123'))

        response = client.get('/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Administrator rejimi')
        self.assertContains(response, 'Admin panel')
        self.assertContains(response, 'Yangi buyurtma')

    def test_seller_sidebar_hides_admin_panel_and_keeps_order_create(self):
        client = Client()
        self.assertTrue(client.login(username='seller_role', password='seller123'))

        response = client.get('/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Sotuvchi rejimi')
        self.assertContains(response, 'Yangi buyurtma')
        self.assertNotContains(response, 'Admin panel')

    def test_viewer_sidebar_is_read_only(self):
        client = Client()
        self.assertTrue(client.login(username='viewer_role', password='viewer123'))

        response = client.get('/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Kuzatuvchi rejimi')
        self.assertContains(response, 'Read')
        self.assertNotContains(response, 'Yangi buyurtma')
        self.assertNotContains(response, 'Admin panel')
