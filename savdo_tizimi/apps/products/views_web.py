from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db.models import Q
from apps.accounts.decorators import seller_or_admin_required
from .models import Category, Product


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
def product_list(request):
    qs = Product.objects.select_related('category').all()
    q = request.GET.get('q', '').strip()
    selected_category = request.GET.get('category', '').strip()
    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(sku__icontains=q))
    if selected_category:
        qs = qs.filter(category_id=selected_category)

    categories = Category.objects.order_by('name')
    context = {
        'products': qs,
        'categories': categories,
        'filters_active': bool(q or selected_category),
        'total_products': qs.count(),
        'active_products': qs.filter(is_active=True).count(),
        'low_stock_count': qs.filter(stock__gt=0, stock__lte=5).count(),
        'out_of_stock_count': qs.filter(stock=0).count(),
    }
    return render(request, 'products/list.html', context)


@login_required
@seller_or_admin_required
def product_create(request):
    if request.method == 'POST':
        product = Product(
            name=request.POST['name'],
            sku=request.POST['sku'],
            category_id=request.POST.get('category') or None,
            price=request.POST['price'],
            stock=request.POST.get('stock', 0),
            unit=request.POST.get('unit', 'dona'),
        )
        try:
            product.full_clean()
            product.save()
            messages.success(request, 'Mahsulot qo\'shildi.')
            return redirect('product-list')
        except ValidationError as exc:
            messages.error(request, format_validation_error(exc))
    categories = Category.objects.all()
    return render(request, 'products/form.html', {'categories': categories})


@login_required
@seller_or_admin_required
def product_edit(request, pk):
    product    = get_object_or_404(Product, pk=pk)
    categories = Category.objects.all()
    if request.method == 'POST':
        product.name     = request.POST['name']
        product.sku      = request.POST['sku']
        product.category_id = request.POST.get('category') or None
        product.price    = request.POST['price']
        product.stock    = request.POST.get('stock', 0)
        product.unit     = request.POST.get('unit', 'dona')
        product.is_active = 'is_active' in request.POST
        try:
            product.full_clean()
            product.save()
            messages.success(request, 'Mahsulot yangilandi.')
            return redirect('product-list')
        except ValidationError as exc:
            messages.error(request, format_validation_error(exc))
    return render(request, 'products/form.html', {'product': product, 'categories': categories})
