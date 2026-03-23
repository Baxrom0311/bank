from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Sum, Q
from django.utils import timezone
from datetime import timedelta
import json

from apps.orders.models import Order
from apps.products.models import Product
from apps.customers.models import Customer


@login_required
def dashboard(request):
    today = timezone.now().date()
    today_start = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)

    # Stat cards
    today_orders  = Order.objects.filter(created_at__gte=today_start).count()
    today_revenue = Order.objects.filter(
        created_at__gte=today_start, status='completed'
    ).aggregate(t=Sum('total_amount'))['t'] or 0

    total_orders    = Order.objects.count()
    total_products  = Product.objects.filter(is_active=True).count()
    total_customers = Customer.objects.count()
    low_stock       = Product.objects.filter(is_active=True, stock__lte=5).count()

    # Recent orders
    recent_orders = Order.objects.select_related('customer').order_by('-created_at')[:8]

    # Low stock products
    low_stock_products = Product.objects.filter(is_active=True, stock__lte=5).order_by('stock')[:8]

    # Chart: last 7 days sales
    chart_labels = []
    chart_data   = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        day_start = timezone.datetime.combine(day, timezone.datetime.min.time()).replace(tzinfo=timezone.utc)
        day_end   = timezone.datetime.combine(day, timezone.datetime.max.time()).replace(tzinfo=timezone.utc)
        revenue = Order.objects.filter(
            created_at__range=(day_start, day_end),
            status='completed'
        ).aggregate(t=Sum('total_amount'))['t'] or 0
        chart_labels.append(day.strftime('%d-%b'))
        chart_data.append(float(revenue))

    # Status donut
    status_data = [
        Order.objects.filter(status='new').count(),
        Order.objects.filter(status='processing').count(),
        Order.objects.filter(status='completed').count(),
        Order.objects.filter(status='cancelled').count(),
    ]

    return render(request, 'dashboard.html', {
        'today':              today,
        'today_orders':       today_orders,
        'today_revenue':      today_revenue,
        'total_orders':       total_orders,
        'total_products':     total_products,
        'total_customers':    total_customers,
        'low_stock':          low_stock,
        'recent_orders':      recent_orders,
        'low_stock_products': low_stock_products,
        'chart_labels':       json.dumps(chart_labels),
        'chart_data':         json.dumps(chart_data),
        'status_data':        json.dumps(status_data),
    })


@login_required
def order_list(request):
    qs = Order.objects.select_related('customer').prefetch_related('items').order_by('-created_at')
    q       = request.GET.get('q', '')
    status  = request.GET.get('status', '')
    payment = request.GET.get('payment', '')
    if q:
        qs = qs.filter(Q(customer__full_name__icontains=q) | Q(customer__phone__icontains=q))
    if status:
        qs = qs.filter(status=status)
    if payment:
        qs = qs.filter(payment_status=payment)
    paginator  = Paginator(qs, 20)
    page_obj   = paginator.get_page(request.GET.get('page'))
    return render(request, 'orders/list.html', {'page_obj': page_obj})


@login_required
def product_list(request):
    from apps.products.models import Category
    qs       = Product.objects.select_related('category').filter(is_active=True)
    q        = request.GET.get('q', '')
    category = request.GET.get('category', '')
    stock    = request.GET.get('stock', '')
    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(sku__icontains=q))
    if category:
        qs = qs.filter(category_id=category)
    if stock == 'low':
        qs = qs.filter(stock__lte=5, stock__gt=0)
    elif stock == 'out':
        qs = qs.filter(stock=0)
    categories = Category.objects.all()
    return render(request, 'products/list.html', {'products': qs, 'categories': categories})


@login_required
def customer_list(request):
    qs = Customer.objects.all()
    q  = request.GET.get('q', '')
    if q:
        qs = qs.filter(Q(full_name__icontains=q) | Q(phone__icontains=q))
    return render(request, 'customers/list.html', {'customers': qs})
