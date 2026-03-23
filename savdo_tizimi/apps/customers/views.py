from rest_framework import viewsets, filters
from apps.accounts.permissions import IsAdminOrSellerOrReadOnly
from .models import Customer
from .serializers import CustomerSerializer


class CustomerViewSet(viewsets.ModelViewSet):
    queryset         = Customer.objects.all()
    serializer_class = CustomerSerializer
    permission_classes = [IsAdminOrSellerOrReadOnly]
    filter_backends  = [filters.SearchFilter, filters.OrderingFilter]
    search_fields    = ['full_name', 'phone', 'email']
    ordering_fields  = ['full_name', 'created_at']
