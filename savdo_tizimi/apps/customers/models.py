from django.db import models


class Customer(models.Model):
    """Mijoz — buyurtma beruvchi shaxs yoki tashkilot."""

    full_name  = models.CharField(max_length=200, verbose_name='To\'liq ismi')
    phone      = models.CharField(max_length=20, unique=True, verbose_name='Telefon')
    email      = models.EmailField(blank=True, null=True, verbose_name='Email')
    address    = models.TextField(blank=True, verbose_name='Manzil')
    note       = models.TextField(blank=True, verbose_name='Izoh')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name        = 'Mijoz'
        verbose_name_plural = 'Mijozlar'
        ordering            = ['full_name']

    def __str__(self):
        return f'{self.full_name} ({self.phone})'

    @property
    def total_orders(self):
        return self.orders.count()

    @property
    def total_spent(self):
        from django.db.models import Sum
        result = self.orders.filter(
            status='completed'
        ).aggregate(total=Sum('total_amount'))
        return result['total'] or 0
