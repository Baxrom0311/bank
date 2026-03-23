from rest_framework import viewsets, filters
from rest_framework.renderers import JSONRenderer, TemplateHTMLRenderer
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from apps.accounts.permissions import IsAdminOrSellerOrReadOnly, is_admin_or_seller
from .models import Category, Product
from .serializers import CategorySerializer, ProductSerializer


class CategoryViewSet(viewsets.ModelViewSet):
    queryset         = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAdminOrSellerOrReadOnly]
    filter_backends  = [filters.SearchFilter]
    search_fields    = ['name']


class ProductViewSet(viewsets.ModelViewSet):
    serializer_class = ProductSerializer
    permission_classes = [IsAdminOrSellerOrReadOnly]
    renderer_classes = [JSONRenderer, TemplateHTMLRenderer]
    filter_backends  = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'unit', 'is_active']
    search_fields    = ['name', 'sku']
    ordering_fields  = ['name', 'price', 'stock']

    def get_queryset(self):
        queryset = Product.objects.select_related('category').all()
        if not is_admin_or_seller(self.request.user):
            queryset = queryset.filter(is_active=True)
        return queryset

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)

        if request.accepted_renderer.format == 'html':
            products = list(page) if page is not None else list(queryset)
            page_obj = getattr(self.paginator, 'page', None) if page is not None else None
            return Response(
                self._get_list_context(request, queryset, products, page_obj),
                template_name='api/products/list.html',
            )

        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    def retrieve(self, request, *args, **kwargs):
        product = self.get_object()

        if request.accepted_renderer.format == 'html':
            return Response(
                {
                    'product': product,
                    'json_url': self._query_url(request, format='json'),
                },
                template_name='api/products/detail.html',
            )

        serializer = self.get_serializer(product)
        return Response(serializer.data)

    def _get_list_context(self, request, queryset, products, page_obj):
        return {
            'products': products,
            'categories': Category.objects.order_by('name'),
            'total_count': queryset.count(),
            'page_obj': page_obj,
            'query_suffix': self._query_suffix(request, exclude={'page'}),
            'json_url': self._query_url(request, format='json'),
            'filters_active': any(
                request.GET.get(key)
                for key in ('search', 'category', 'unit', 'is_active', 'ordering')
            ),
            'stock_summary': {
                'low': queryset.filter(stock__gt=0, stock__lte=5).count(),
                'out': queryset.filter(stock=0).count(),
                'active': queryset.filter(is_active=True).count(),
            },
        }

    def _query_suffix(self, request, exclude=None):
        params = request.GET.copy()
        for key in exclude or set():
            params.pop(key, None)

        encoded = params.urlencode()
        return f'&{encoded}' if encoded else ''

    def _query_url(self, request, **updates):
        params = request.GET.copy()
        for key, value in updates.items():
            if value in (None, ''):
                params.pop(key, None)
            else:
                params[key] = value

        encoded = params.urlencode()
        return f'?{encoded}' if encoded else ''
