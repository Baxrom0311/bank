from django.db import models, transaction
from django.db.models import Sum
from django.core.validators import MinValueValidator
from django.conf import settings
from apps.customers.models import Customer
from apps.products.models import Product


class Order(models.Model):
    """
    Buyurtma.
    Har bir buyurtma bir mijozga tegishli bo'lib, bir yoki ko'p
    OrderItem lardan iborat bo'ladi.
    total_amount avtomatik hisoblanadi — qo'lda o'zgartirish shart emas.
    """

    class Status(models.TextChoices):
        NEW        = 'new',        'Yangi'
        PROCESSING = 'processing', 'Jarayonda'
        COMPLETED  = 'completed',  'Tugallandi'
        CANCELLED  = 'cancelled',  'Bekor qilindi'

    class PaymentStatus(models.TextChoices):
        UNPAID  = 'unpaid',  'To\'lanmagan'
        PARTIAL = 'partial', 'Qisman to\'langan'
        PAID    = 'paid',    'To\'liq to\'langan'

    customer = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT,       # Mijozni o'chirib bo'lmaydi, buyurtmasi bor
        related_name='orders',
        verbose_name='Mijoz',
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_orders',
        verbose_name='Kim kiritgan',
    )
    status = models.CharField(
        max_length=15,
        choices=Status.choices,
        default=Status.NEW,
        verbose_name='Holati',
    )
    payment_status = models.CharField(
        max_length=10,
        choices=PaymentStatus.choices,
        default=PaymentStatus.UNPAID,
        verbose_name='To\'lov holati',
    )
    total_amount = models.DecimalField(
        max_digits=16,
        decimal_places=2,
        default=0,
        verbose_name='Jami summa',
        help_text='Avtomatik hisoblanadi — qo\'lda o\'zgartirmang',
    )
    note       = models.TextField(blank=True, verbose_name='Izoh')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name        = 'Buyurtma'
        verbose_name_plural = 'Buyurtmalar'
        ordering            = ['-created_at']

    def __str__(self):
        return f'Buyurtma #{self.id} — {self.customer.full_name} ({self.get_status_display()})'

    def recalculate_total(self):
        """
        Barcha OrderItem lardan jami summani qayta hisoblaydi.
        OrderItem saqlanganda yoki o'chirilganda qayta chaqiriladi.
        """
        result = self.items.aggregate(total=Sum('subtotal'))
        self.total_amount = result['total'] or 0
        self.save(update_fields=['total_amount', 'updated_at'])

    @transaction.atomic
    def cancel(self, payment_status=None, note=None):
        """
        Buyurtmani bekor qiladi va qoldiqlarni qaytaradi.
        Faqat new yoki processing holatdagi buyurtmalarni bekor qilish mumkin.
        """
        if self.status == self.Status.COMPLETED:
            raise ValueError("Tugallangan buyurtmani bekor qilib bo'lmaydi.")
        if self.status == self.Status.CANCELLED:
            raise ValueError("Buyurtma allaqachon bekor qilingan.")
        if payment_status is not None and payment_status not in self.PaymentStatus.values:
            raise ValueError("Noto'g'ri to'lov holati yuborildi.")

        # Har bir item mahsulotining qoldiqini qaytaramiz
        for item in self.items.select_related('product'):
            item.product.increase_stock(item.quantity)

        self.status = self.Status.CANCELLED
        update_fields = ['status', 'updated_at']
        if payment_status is not None:
            self.payment_status = payment_status
            update_fields.append('payment_status')
        if note is not None:
            self.note = note
            update_fields.append('note')
        self.save(update_fields=update_fields)
        return self

    def transition(self, status=None, payment_status=None, note=None):
        next_status = status or self.status
        next_payment_status = payment_status or self.payment_status

        if next_status not in self.Status.values:
            raise ValueError("Noto'g'ri buyurtma holati yuborildi.")
        if next_payment_status not in self.PaymentStatus.values:
            raise ValueError("Noto'g'ri to'lov holati yuborildi.")
        if self.status == self.Status.CANCELLED:
            raise ValueError("Bekor qilingan buyurtmani o'zgartirib bo'lmaydi.")
        if self.status == self.Status.COMPLETED and next_status != self.Status.COMPLETED:
            raise ValueError("Tugallangan buyurtma statusini o'zgartirib bo'lmaydi.")

        if next_status == self.Status.CANCELLED:
            return self.cancel(payment_status=next_payment_status, note=note)

        self.status = next_status
        self.payment_status = next_payment_status
        update_fields = ['status', 'payment_status', 'updated_at']
        if note is not None:
            self.note = note
            update_fields.append('note')
        self.save(update_fields=update_fields)
        return self


class OrderItem(models.Model):
    """
    Buyurtma elementi — qaysi mahsulotdan nechta.

    unit_price: buyurtma vaqtidagi narx (mahsulot narxi o'zgarsada bu o'zgarmaydi).
    subtotal: quantity × unit_price (avtomatik hisoblanadi).
    """

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name='Buyurtma',
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name='order_items',
        verbose_name='Mahsulot',
    )
    quantity = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
        verbose_name='Miqdori',
    )
    unit_price = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        verbose_name='Birlik narxi (snapshot)',
        help_text='Buyurtma vaqtidagi narx — keyinchalik o\'zgarmaydi',
    )
    subtotal = models.DecimalField(
        max_digits=16,
        decimal_places=2,
        default=0,
        verbose_name='Yig\'indi',
    )

    class Meta:
        verbose_name        = 'Buyurtma elementi'
        verbose_name_plural = 'Buyurtma elementlari'
        unique_together     = ('order', 'product')   # Bir buyurtmada bir mahsulot bir marta

    def __str__(self):
        return f'{self.product.name} x {self.quantity} = {self.subtotal:,.0f} so\'m'

    def save(self, *args, **kwargs):
        """
        Saqlashdan oldin:
        1. unit_price ni mahsulotning joriy narxidan olamiz (agar yangi bo'lsa)
        2. subtotal ni hisoblaymiz
        """
        if self.unit_price is None:
            self.unit_price = self.product.price
        self.subtotal = self.quantity * self.unit_price
        super().save(*args, **kwargs)
        # Buyurtmaning jami summasini yangilaymiz
        self.order.recalculate_total()

    def delete(self, *args, **kwargs):
        order = self.order
        super().delete(*args, **kwargs)
        order.recalculate_total()
