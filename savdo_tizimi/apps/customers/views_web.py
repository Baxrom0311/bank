from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db.models import Q, Sum, Count, DecimalField, Value
from django.db.models.functions import Coalesce
from apps.accounts.decorators import seller_or_admin_required
from .models import Customer


def format_validation_error(exc):
    if hasattr(exc, 'message_dict'):
        parts = []
        for field, errors in exc.message_dict.items():
            parts.append(f"{field}: {', '.join(errors)}")
        return '; '.join(parts)
    if hasattr(exc, 'messages'):
        return '; '.join(exc.messages)
    return str(exc)


@login_required
def customer_list(request):
    qs = Customer.objects.annotate(
        order_count=Count('orders'),
        completed_spent=Coalesce(
            Sum('orders__total_amount', filter=Q(orders__status='completed')),
            Value(0),
            output_field=DecimalField(max_digits=14, decimal_places=2),
        ),
    )
    q = request.GET.get('q', '')
    if q:
        qs = qs.filter(Q(full_name__icontains=q) | Q(phone__icontains=q))
    qs = qs.order_by('full_name')
    paginator = Paginator(qs, 25)
    page_obj  = paginator.get_page(request.GET.get('page'))
    return render(request, 'customers/list.html', {'page_obj': page_obj})


@login_required
def customer_detail(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    orders   = customer.orders.prefetch_related('items').order_by('-created_at')
    completed = orders.filter(status='completed')
    total_spent = completed.aggregate(s=Sum('total_amount'))['s'] or 0
    return render(request, 'customers/detail.html', {
        'customer':        customer,
        'orders':          orders,
        'order_count':     orders.count(),
        'completed_count': completed.count(),
        'total_spent':     total_spent,
    })


@login_required
@seller_or_admin_required
def customer_create(request):
    if request.method == 'POST':
        customer = Customer(
            full_name=request.POST['full_name'],
            phone=request.POST['phone'],
            email=request.POST.get('email') or None,
            address=request.POST.get('address', ''),
            note=request.POST.get('note', ''),
        )
        try:
            customer.full_clean()
            customer.save()
            messages.success(request, 'Mijoz qo\'shildi.')
            return redirect('customer-list')
        except ValidationError as exc:
            messages.error(request, format_validation_error(exc))
    return render(request, 'customers/form.html')


@login_required
@seller_or_admin_required
def customer_edit(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    if request.method == 'POST':
        customer.full_name = request.POST['full_name']
        customer.phone     = request.POST['phone']
        customer.email     = request.POST.get('email') or None
        customer.address   = request.POST.get('address', '')
        customer.note      = request.POST.get('note', '')
        try:
            customer.full_clean()
            customer.save()
            messages.success(request, 'Mijoz yangilandi.')
            return redirect('customer-detail', pk=customer.pk)
        except ValidationError as exc:
            messages.error(request, format_validation_error(exc))
    return render(request, 'customers/form.html', {'customer': customer})
