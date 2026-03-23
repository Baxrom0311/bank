from django.urls import path
from .views import SalesReportView, TopProductsView, TopCustomersView, StockReportView

urlpatterns = [
    path('sales/',         SalesReportView.as_view(),    name='report-sales'),
    path('top-products/',  TopProductsView.as_view(),    name='report-top-products'),
    path('top-customers/', TopCustomersView.as_view(),   name='report-top-customers'),
    path('stock/',         StockReportView.as_view(),    name='report-stock'),
]
