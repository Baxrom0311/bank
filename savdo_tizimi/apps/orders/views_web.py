"""
Django template-based (HTML) views — API emas, brauzer uchun.
"""
import json
import re
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Sum
from django.utils import timezone
from datetime import timedelta

from apps.accounts.decorators import seller_or_admin_required
from .models import Order, OrderItem
from apps.customers.models import Customer
from apps.products.models import Product
from .services import create_order


def parse_order_form_items(post_data):
    items_data = {}
    for key, val in post_data.items():
        if not key.startswith('items['):
            continue

        match = re.match(r'items\[(\d+)\]\[(\w+)\]', key)
        if match:
            idx, field = match.group(1), match.group(2)
            items_data.setdefault(idx, {})[field] = val

    parsed_items = []
    for item in items_data.values():
        product_id = item.get('product')
        quantity = item.get('quantity', 1)
        if not product_id:
            continue
        parsed_items.append({
            'product_id': product_id,
            'quantity': quantity,
        })

    return parsed_items


@login_required
def dashboard(request):
    now = timezone.now()

    # KPI: bu oy
    this_month = Order.objects.filter(
        created_at__year=now.year, created_at__month=now.month
    )
    last_month = Order.objects.filter(
        created_at__year=(now - timedelta(days=30)).year,
        created_at__month=(now - timedelta(days=30)).month,
    )
    this_revenue = this_month.filter(status='completed').aggregate(s=Sum('total_amount'))['s'] or 0
    last_revenue = last_month.filter(status='completed').aggregate(s=Sum('total_amount'))['s'] or 0
    delta_pct = ((this_revenue - last_revenue) / last_revenue * 100) if last_revenue else 0

    kpis = [
        {
            'label': 'Bu oy daromad',
            'value': f"{this_revenue:,.0f} so'm",
            'delta_class': 'delta-up' if delta_pct >= 0 else 'delta-down',
            'delta_icon': 'bi-arrow-up-right' if delta_pct >= 0 else 'bi-arrow-down-right',
            'delta_text': f"{abs(delta_pct):.0f}% o'tgan oyga nisbatan",
            'icon': 'bi-currency-exchange',
            'icon_bg': 'rgba(45,206,137,.12)',
            'icon_color': '#2dce89',
        },
        {
            'label': 'Jami buyurtmalar',
            'value': Order.objects.count(),
            'delta_class': 'delta-up',
            'delta_icon': 'bi-receipt',
            'delta_text': f"Bu oy: {this_month.count()} ta",
            'icon': 'bi-receipt',
            'icon_bg': 'rgba(108,143,255,.12)',
            'icon_color': '#6c8fff',
        },
        {
            'label': 'Faol mijozlar',
            'value': Customer.objects.count(),
            'delta_class': '',
            'delta_icon': 'bi-people',
            'delta_text': 'Ro\'yxatga olingan',
            'icon': 'bi-people',
            'icon_bg': 'rgba(155,89,247,.12)',
            'icon_color': '#9b59f7',
        },
        {
            'label': 'Mahsulotlar',
            'value': Product.objects.filter(is_active=True).count(),
            'delta_class': '',
            'delta_icon': 'bi-box-seam',
            'delta_text': f"Qoldiqsiz: {Product.objects.filter(stock=0).count()} ta",
            'icon': 'bi-box-seam',
            'icon_bg': 'rgba(244,169,66,.12)',
            'icon_color': '#f4a942',
        },
    ]

    # So'nggi 7 kun savdosi
    week_amounts = []
    week_days = []
    for i in range(6, -1, -1):
        day = now - timedelta(days=i)
        amt = Order.objects.filter(
            created_at__date=day.date(), status='completed'
        ).aggregate(s=Sum('total_amount'))['s'] or 0
        week_amounts.append(float(amt))
        week_days.append(day.strftime('%d.%m'))

    # Buyurtma holatlari
    total_orders = Order.objects.count() or 1
    order_stats = [
        {'label': 'Yangi',      'count': Order.objects.filter(status='new').count(),        'color': '#6c8fff'},
        {'label': 'Jarayonda',  'count': Order.objects.filter(status='processing').count(), 'color': '#f4a942'},
        {'label': 'Tugallandi', 'count': Order.objects.filter(status='completed').count(),  'color': '#2dce89'},
        {'label': 'Bekor',      'count': Order.objects.filter(status='cancelled').count(),  'color': '#f5365c'},
    ]
    for row in order_stats:
        row['pct'] = round(row['count'] / total_orders * 100)

    # Kam qoldiq
    low_stock = Product.objects.filter(is_active=True, stock__lte=5).order_by('stock')[:6]

    # So'nggi buyurtmalar
    recent_orders = Order.objects.select_related(
        'customer', 'created_by'
    ).prefetch_related('items').order_by('-created_at')[:8]

    return render(request, 'dashboard.html', {
        'kpis': kpis,
        'week_amounts': json.dumps(week_amounts),
        'week_days': week_days,
        'order_stats': order_stats,
        'low_stock': low_stock,
        'recent_orders': recent_orders,
    })


@login_required
def order_list(request):
    qs = Order.objects.select_related('customer', 'created_by').prefetch_related('items')
    q = request.GET.get('q', '')
    if q:
        qs = qs.filter(Q(customer__full_name__icontains=q) | Q(customer__phone__icontains=q))
    if request.GET.get('status'):
        qs = qs.filter(status=request.GET['status'])
    if request.GET.get('payment_status'):
        qs = qs.filter(payment_status=request.GET['payment_status'])
    qs = qs.order_by('-created_at')

    paginator = Paginator(qs, 20)
    page_obj  = paginator.get_page(request.GET.get('page'))
    return render(request, 'orders/list.html', {'page_obj': page_obj})


@login_required
def order_detail(request, pk):
    order = get_object_or_404(
        Order.objects.select_related('customer', 'created_by').prefetch_related('items__product'),
        pk=pk
    )
    return render(request, 'orders/detail.html', {'order': order})


@login_required
@seller_or_admin_required
def order_create(request):
    if request.method == 'POST':
        customer_id    = request.POST.get('customer')
        payment_status = request.POST.get('payment_status', 'unpaid')
        note           = request.POST.get('note', '')
        items = parse_order_form_items(request.POST)

        if not customer_id or not items:
            messages.error(request, 'Mijoz va kamida bitta mahsulot tanlang.')
            return redirect('order-create')

        try:
            customer = Customer.objects.get(pk=customer_id)
            order = create_order(
                customer=customer,
                created_by=request.user,
                payment_status=payment_status,
                note=note,
                items=items,
            )
            messages.success(request, f'Buyurtma #{order.id} muvaffaqiyatli yaratildi!')
            return redirect('order-detail', pk=order.pk)

        except (Customer.DoesNotExist, ValueError) as e:
            messages.error(request, str(e))
            return redirect('order-create')

    customers = Customer.objects.all().order_by('full_name')
    products  = Product.objects.filter(is_active=True, stock__gt=0).select_related('category')
    products_json = json.dumps([
        {'id': p.id, 'name': p.name, 'price': float(p.price), 'stock': p.stock, 'unit': p.unit}
        for p in products
    ])
    return render(request, 'orders/create.html', {
        'customers': customers,
        'products': products,
        'products_json': products_json,
        'selected_customer_id': request.GET.get('customer', ''),
    })


@login_required
@seller_or_admin_required
def order_status_update(request, pk):
    if request.method == 'POST':
        order = get_object_or_404(Order, pk=pk)
        try:
            order.transition(
                status=request.POST.get('status'),
                payment_status=request.POST.get('payment_status'),
            )
            messages.success(request, 'Status yangilandi.')
        except ValueError as exc:
            messages.error(request, str(exc))
    return redirect('order-detail', pk=pk)


@login_required
@seller_or_admin_required
def order_cancel(request, pk):
    if request.method == 'POST':
        order = get_object_or_404(Order, pk=pk)
        try:
            order.cancel()
            messages.success(request, f'Buyurtma #{order.id} bekor qilindi.')
        except ValueError as e:
            messages.error(request, str(e))
    return redirect('order-detail', pk=pk)
