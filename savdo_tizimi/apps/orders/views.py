from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from apps.accounts.permissions import IsAdminOrSellerOrReadOnly
from .models import Order
from .serializers import OrderSerializer, OrderCreateSerializer, OrderStatusUpdateSerializer


class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.select_related(
        'customer', 'created_by'
    ).prefetch_related('items__product')
    permission_classes = [IsAdminOrSellerOrReadOnly]
    filter_backends  = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'payment_status', 'customer']
    search_fields    = ['customer__full_name', 'customer__phone']
    ordering_fields  = ['created_at', 'total_amount']

    def get_serializer_class(self):
        if self.action == 'create':
            return OrderCreateSerializer
        if self.action in {'update', 'partial_update', 'update_status'}:
            return OrderStatusUpdateSerializer
        return OrderSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = serializer.save()
        headers = self.get_success_headers({})
        return Response(
            OrderSerializer(order, context=self.get_serializer_context()).data,
            status=status.HTTP_201_CREATED,
            headers=headers,
        )

    def update(self, request, *args, **kwargs):
        return self._update_order(request, partial=False)

    def partial_update(self, request, *args, **kwargs):
        return self._update_order(request, partial=True)

    def destroy(self, request, *args, **kwargs):
        return Response(
            {'detail': "Buyurtmani o'chirish o'rniga uni bekor qiling."},
            status=status.HTTP_405_METHOD_NOT_ALLOWED,
        )

    def _update_order(self, request, partial):
        order = self.get_object()
        serializer = self.get_serializer(order, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)

        try:
            order.transition(
                status=serializer.validated_data.get('status'),
                payment_status=serializer.validated_data.get('payment_status'),
                note=serializer.validated_data.get('note'),
            )
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(OrderSerializer(order).data)

    @action(detail=True, methods=['patch'], url_path='status')
    def update_status(self, request, pk=None):
        """PATCH /api/orders/{id}/status/ — status, to'lov va izohni o'zgartirish."""
        return self._update_order(request, partial=True)
