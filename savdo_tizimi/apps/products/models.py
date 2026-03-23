from django.db import models
from django.db.models import F
from django.core.validators import MinValueValidator
from django.utils import timezone


class Category(models.Model):
    """Mahsulot kategoriyasi."""

    name        = models.CharField(max_length=100, unique=True, verbose_name='Nomi')
    description = models.TextField(blank=True, verbose_name='Tavsif')
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name        = 'Kategoriya'
        verbose_name_plural = 'Kategoriyalar'
        ordering            = ['name']

    def __str__(self):
        return self.name


class Product(models.Model):
    """Mahsulot — savdo ob'ekti."""

    class Unit(models.TextChoices):
        PIECE  = 'dona',  'Dona'
        KG     = 'kg',    'Kilogram'
        LITRE  = 'litr',  'Litr'
        METRE  = 'metr',  'Metr'
        PACK   = 'pachka','Pachka'

    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='products',
        verbose_name='Kategoriya',
    )
    name = models.CharField(max_length=200, verbose_name='Nomi')
    sku  = models.CharField(
        max_length=50,
        unique=True,
        verbose_name='SKU (mahsulot kodi)',
        help_text='Unikal mahsulot identifikatori, masalan: PROD-001',
    )
    description = models.TextField(blank=True, verbose_name='Tavsif')
    price = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        verbose_name='Narxi (so\'m)',
    )
    stock = models.PositiveIntegerField(
        default=0,
        verbose_name='Qoldiq (miqdor)',
    )
    unit = models.CharField(
        max_length=10,
        choices=Unit.choices,
        default=Unit.PIECE,
        verbose_name='O\'lchov birligi',
    )
    is_active  = models.BooleanField(default=True, verbose_name='Faolmi?')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name        = 'Mahsulot'
        verbose_name_plural = 'Mahsulotlar'
        ordering            = ['name']

    def __str__(self):
        return f'{self.name} [{self.sku}]'

    @property
    def is_in_stock(self):
        """Qoldiq bor-yo'qligini tekshiradi."""
        return self.stock > 0

    def reduce_stock(self, quantity: int):
        """
        Qoldiqni kamaytiradi.
        Yetarli qoldiq bo'lmasa ValueError ko'taradi.
        Bu metod atomic transaction ichida chaqirilishi kerak.
        """
        if quantity <= 0:
            raise ValueError("Miqdor musbat bo'lishi kerak.")

        updated = Product.objects.filter(
            pk=self.pk,
            stock__gte=quantity,
        ).update(
            stock=F('stock') - quantity,
            updated_at=timezone.now(),
        )
        if not updated:
            current_stock = Product.objects.filter(pk=self.pk).values_list('stock', flat=True).first()
            raise ValueError(
                f"'{self.name}' mahsulotidan yetarli qoldiq yo'q. "
                f"Mavjud: {current_stock or 0}, so'ralgan: {quantity}"
            )
        self.refresh_from_db(fields=['stock', 'updated_at'])

    def increase_stock(self, quantity: int):
        """Qoldiqni oshiradi (buyurtma bekor qilinganda ishlatiladi)."""
        if quantity <= 0:
            raise ValueError("Miqdor musbat bo'lishi kerak.")

        Product.objects.filter(pk=self.pk).update(
            stock=F('stock') + quantity,
            updated_at=timezone.now(),
        )
        self.refresh_from_db(fields=['stock', 'updated_at'])
