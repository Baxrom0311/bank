import json
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count, Q
from django.utils import timezone
from datetime import timedelta
from apps.orders.models import Order, OrderItem
from apps.products.models import Product


@login_required
def reports_index(request):
    days = int(request.GET.get('days', 30))
    since = timezone.now() - timedelta(days=days)

    completed_qs = Order.objects.filter(
        created_at__gte=since, status='completed'
    )
    all_qs = Order.objects.filter(created_at__gte=since)

    # Umumiy ko'rsatkichlar
    revenue     = completed_qs.aggregate(s=Sum('total_amount'))['s'] or 0
    total_orders = all_qs.count()
    completed_count = completed_qs.count()
    avg_order   = (revenue / completed_count) if completed_count else 0

    summary = {
        'revenue':       revenue,
        'total_orders':  total_orders,
        'completed':     completed_count,
        'avg_order':     avg_order,
        'unpaid':        all_qs.filter(payment_status='unpaid').count(),
        'partial':       all_qs.filter(payment_status='partial').count(),
        'paid':          all_qs.filter(payment_status='paid').count(),
    }

    # Eng ko'p sotilgan 8 mahsulot
    top_raw = (
        OrderItem.objects
        .filter(order__status='completed', order__created_at__gte=since)
        .values('product__name')
        .annotate(qty=Sum('quantity'))
        .order_by('-qty')[:8]
    )
    max_qty = top_raw[0]['qty'] if top_raw else 1
    top_products = [
        {'name': r['product__name'], 'qty': r['qty'],
         'pct': round(r['qty'] / max_qty * 100)}
        for r in top_raw
    ]

    # Eng faol 8 mijoz (daromad bo'yicha)
    cust_raw = (
        Order.objects
        .filter(status='completed', created_at__gte=since)
        .values('customer__full_name')
        .annotate(spent=Sum('total_amount'))
        .order_by('-spent')[:8]
    )
    max_spent = float(cust_raw[0]['spent']) if cust_raw else 1
    top_customers = [
        {'name': r['customer__full_name'],
         'spent': float(r['spent']),
         'pct': round(float(r['spent']) / max_spent * 100)}
        for r in cust_raw
    ]

    # Kunlik savdo (oxirgi 14 kun)
    now = timezone.now()
    daily_data = []
    for i in range(13, -1, -1):
        day = now - timedelta(days=i)
        amt = Order.objects.filter(
            created_at__date=day.date(), status='completed'
        ).aggregate(s=Sum('total_amount'))['s'] or 0
        daily_data.append({
            'date':   day.strftime('%d.%m'),
            'label':  day.strftime('%d'),
            'amount': float(amt),
        })

    # Qoldiq holati
    stock_stats = [
        {'label': 'Tugagan (0 ta)',    'count': Product.objects.filter(stock=0, is_active=True).count(),               'color': 'var(--red)'},
        {'label': 'Kam (1–5 ta)',      'count': Product.objects.filter(stock__gt=0, stock__lte=5, is_active=True).count(),'color': 'var(--amber)'},
        {'label': 'Yaxshi (6+ ta)',    'count': Product.objects.filter(stock__gt=5, is_active=True).count(),            'color': 'var(--green)'},
        {'label': 'Faol emas',         'count': Product.objects.filter(is_active=False).count(),                        'color': 'var(--text3)'},
    ]

    periods = [(7, '7 kun'), (30, '30 kun'), (90, '3 oy'), (365, '1 yil')]

    return render(request, 'reports/index.html', {
        'summary':       summary,
        'top_products':  top_products,
        'top_customers': top_customers,
        'daily_data':    json.dumps(daily_data),
        'stock_stats':   stock_stats,
        'periods':       periods,
        'current_days':  days,
    })
