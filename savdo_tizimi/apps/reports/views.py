from django.db.models import Sum, Count, F
from django.utils import timezone
from datetime import timedelta
from rest_framework.views import APIView
from rest_framework.response import Response
from apps.orders.models import Order, OrderItem
from apps.products.models import Product


class SalesReportView(APIView):
    """GET /api/reports/sales/?days=30 — oxirgi N kundagi savdo."""
    def get(self, request):
        days     = int(request.query_params.get('days', 30))
        since    = timezone.now() - timedelta(days=days)
        orders   = Order.objects.filter(created_at__gte=since, status='completed')
        total    = orders.aggregate(Sum('total_amount'))['total_amount__sum'] or 0
        count    = orders.count()
        return Response({'days': days, 'total_amount': total, 'order_count': count})


class TopProductsView(APIView):
    """GET /api/reports/top-products/?limit=10 — eng ko'p sotilgan mahsulotlar."""
    def get(self, request):
        limit = int(request.query_params.get('limit', 10))
        data  = (
            OrderItem.objects
            .filter(order__status='completed')
            .values('product__id', 'product__name', 'product__sku')
            .annotate(total_qty=Sum('quantity'), total_revenue=Sum('subtotal'))
            .order_by('-total_qty')[:limit]
        )
        return Response(list(data))


class TopCustomersView(APIView):
    """GET /api/reports/top-customers/?limit=10 — eng faol mijozlar."""
    def get(self, request):
        limit = int(request.query_params.get('limit', 10))
        data  = (
            Order.objects
            .filter(status='completed')
            .values('customer__id', 'customer__full_name', 'customer__phone')
            .annotate(order_count=Count('id'), total_spent=Sum('total_amount'))
            .order_by('-total_spent')[:limit]
        )
        return Response(list(data))


class StockReportView(APIView):
    """GET /api/reports/stock/ — hozirgi qoldiq holati."""
    def get(self, request):
        products = Product.objects.filter(is_active=True).values(
            'id', 'name', 'sku', 'stock', 'unit', 'price'
        ).order_by('stock')
        return Response(list(products))
