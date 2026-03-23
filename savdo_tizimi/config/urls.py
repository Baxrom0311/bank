from django.contrib import admin
from django.urls import path, include
from django.contrib.auth.views import LoginView, LogoutView
from django.conf import settings
from django.conf.urls.static import static
from django.http import JsonResponse

from apps.orders.views_web import (
    dashboard, order_list, order_detail, order_create,
    order_status_update, order_cancel,
)
from apps.products.views_web  import product_list, product_create, product_edit
from apps.customers.views_web import customer_list, customer_detail, customer_create, customer_edit
from apps.reports.views_web   import reports_index

admin.site.site_header = settings.ADMIN_SITE_HEADER
admin.site.site_title  = settings.ADMIN_SITE_TITLE
admin.site.index_title = settings.ADMIN_INDEX_TITLE


def health_check(_request):
    return JsonResponse({'status': 'ok'})

urlpatterns = [
    path('admin/', admin.site.urls),
    path('health/', health_check, name='health-check'),

    # Auth
    path('login/',  LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', LogoutView.as_view(next_page='login'),         name='logout'),

    # Dashboard
    path('', dashboard, name='dashboard'),

    # Buyurtmalar
    path('orders/',                 order_list,          name='order-list'),
    path('orders/new/',             order_create,        name='order-create'),
    path('orders/<int:pk>/',        order_detail,        name='order-detail'),
    path('orders/<int:pk>/status/', order_status_update, name='order-status'),
    path('orders/<int:pk>/cancel/', order_cancel,        name='order-cancel'),

    # Mahsulotlar
    path('products/',               product_list,        name='product-list'),
    path('products/new/',           product_create,      name='product-create'),
    path('products/<int:pk>/edit/', product_edit,        name='product-edit'),

    # Mijozlar
    path('customers/',               customer_list,   name='customer-list'),
    path('customers/new/',           customer_create, name='customer-create'),
    path('customers/<int:pk>/',      customer_detail, name='customer-detail'),
    path('customers/<int:pk>/edit/', customer_edit,   name='customer-edit'),

    # Hisobotlar
    path('reports/', reports_index, name='reports'),

    # REST API
    path('api-auth/',      include('rest_framework.urls')),
    path('api/auth/',      include(('apps.accounts.urls', 'accounts_api'), namespace='api-accounts')),
    path('api/products/',  include(('apps.products.urls', 'products_api'), namespace='api-products')),
    path('api/customers/', include(('apps.customers.urls', 'customers_api'), namespace='api-customers')),
    path('api/orders/',    include(('apps.orders.urls', 'orders_api'), namespace='api-orders')),
    path('api/reports/',   include(('apps.reports.urls', 'reports_api'), namespace='api-reports')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
