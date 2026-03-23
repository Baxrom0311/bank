"""
python manage.py seed_data

Tizimga haqiqiyga o'xshash test ma'lumotlarini yuklaydi:
  - 1 admin + 2 sotuvchi foydalanuvchi
  - 6 kategoriya
  - 30 ta mahsulot
  - 15 ta mijoz
  - 40 ta buyurtma (turli status va to'lov holatlari)
"""
import random
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from datetime import timedelta

from apps.accounts.models import CustomUser
from apps.products.models import Category, Product
from apps.customers.models import Customer
from apps.orders.models import Order, OrderItem


# ─── Ma'lumotlar ───────────────────────────────────────────────────

CATEGORIES = [
    ('Oziq-ovqat',       'Un, yog\', shakar va boshqa oziq-ovqat mahsulotlari'),
    ('Ichimliklar',      'Suv, sharbat, choy, kofe'),
    ('Gigiena',          'Sovun, shampun, tish pastasi'),
    ('Uy anjomlar',      'Idish-tovoq, tozalovchi vositalar'),
    ('Elektronika',      'Kichik elektr jihozlari'),
    ('Kiyim-kechak',     'Ko\'ylak, shim, poyabzal'),
]

PRODUCTS = [
    # (nomi, kategoriya, narx, qoldiq, birlik, sku_suffix)
    ('Oltin un (2 kg)',        'Oziq-ovqat',  12500,  85,  'dona', 'UN-001'),
    ('Oltin un (5 kg)',        'Oziq-ovqat',  28000,  42,  'dona', 'UN-002'),
    ('O\'simlik yog\' (1 L)',  'Oziq-ovqat',  18000,  60,  'dona', 'YOG-001'),
    ('Shakar (1 kg)',          'Oziq-ovqat',   8500, 120,  'kg',   'SHK-001'),
    ('Tuz (1 kg)',             'Oziq-ovqat',   2500, 200,  'kg',   'TUZ-001'),
    ('Guruch (1 kg)',          'Oziq-ovqat',  11000,  75,  'kg',   'GUR-001'),
    ('Makaron (400 g)',        'Oziq-ovqat',   5500, 110,  'dona', 'MAK-001'),

    ('Aqua (0.5 L)',           'Ichimliklar',  2000, 240,  'dona', 'AQU-001'),
    ('Aqua (1.5 L)',           'Ichimliklar',  4500, 180,  'dona', 'AQU-002'),
    ('Lipton choy (25 paket)', 'Ichimliklar', 22000,  55,  'dona', 'CHY-001'),
    ('Nescafe (50 g)',         'Ichimliklar', 38000,  30,  'dona', 'KFE-001'),
    ('Pepsi (0.5 L)',          'Ichimliklar',  5500,  90,  'dona', 'PEP-001'),

    ('Safeguard sovun',        'Gigiena',      8500,  70,  'dona', 'SOV-001'),
    ('Head&Shoulders (200ml)', 'Gigiena',     32000,  25,  'dona', 'SHM-001'),
    ('Colgate (100ml)',        'Gigiena',     14000,  48,  'dona', 'TSH-001'),
    ('Gillette станок',        'Gigiena',     45000,  20,  'dona', 'GIL-001'),

    ('Fairy (500ml)',          'Uy anjomlar', 18000,  35,  'dona', 'FRY-001'),
    ('Domestos (500ml)',       'Uy anjomlar', 22000,  28,  'dona', 'DOM-001'),
    ('Ariel (3 kg)',           'Uy anjomlar', 89000,  18,  'dona', 'ARL-001'),
    ('Kir tozalagich',         'Uy anjomlar', 15000,  50,  'dona', 'KIR-001'),

    ('USB kabel (1m)',         'Elektronika', 25000,  40,  'dona', 'USB-001'),
    ('Quloqchin',              'Elektronika', 85000,  12,  'dona', 'QLC-001'),
    ('Zaryadlovchi (10W)',     'Elektronika', 55000,  22,  'dona', 'ZRD-001'),
    ('Powerbank (10000mAh)',   'Elektronika',185000,   8,  'dona', 'PWR-001'),
    ('Noutbuk sumkasi',        'Elektronika', 95000,  15,  'dona', 'SMK-001'),

    ('Ko\'ylak (M)',           'Kiyim-kechak',120000, 25,  'dona', 'KYL-001'),
    ('Ko\'ylak (L)',           'Kiyim-kechak',120000, 20,  'dona', 'KYL-002'),
    ('Shim (32)',              'Kiyim-kechak',185000, 15,  'dona', 'SHM-001K'),
    ('Krossovka (42)',         'Kiyim-kechak',350000,  8,  'dona', 'KRS-001'),
    ('Futbolka',               'Kiyim-kechak', 65000, 35,  'dona', 'FTB-001'),
]

CUSTOMERS = [
    ('Abdullayev Jasur',    '+998901234567'),
    ('Karimova Malika',     '+998912345678'),
    ('Toshmatov Bobur',     '+998923456789'),
    ('Xasanova Nilufar',    '+998934567890'),
    ('Mirzayev Sanjar',     '+998945678901'),
    ('Yunusova Dilorom',    '+998956789012'),
    ('Rahimov Timur',       '+998967890123'),
    ('Nazarova Feruza',     '+998978901234'),
    ('Sultonov Asilbek',    '+998989012345'),
    ('Ergasheva Shaxlo',    '+998990123456'),
    ('Holmatov Firdavs',    '+998901111222'),
    ('Usmonova Zulfiya',    '+998902222333'),
    ('Baxtiyorov Ulug\'bek','+998903333444'),
    ('Qodirov Mansur',      '+998904444555'),
    ('Ismoilova Sarvinoz',  '+998905555666'),
]


class Command(BaseCommand):
    help = 'Test ma\'lumotlarini bazaga yuklaydi'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Avval mavjud test ma\'lumotlarini o\'chiradi',
        )

    def handle(self, *args, **options):
        if options['clear']:
            self.stdout.write(self.style.WARNING('Eski ma\'lumotlar o\'chirilmoqda...'))
            OrderItem.objects.all().delete()
            Order.objects.all().delete()
            Customer.objects.all().delete()
            Product.objects.all().delete()
            Category.objects.all().delete()
            CustomUser.objects.filter(is_superuser=False).delete()
            self.stdout.write(self.style.SUCCESS('O\'chirildi.\n'))

        with transaction.atomic():
            self._create_users()
            cats  = self._create_categories()
            prods = self._create_products(cats)
            custs = self._create_customers()
            self._create_orders(custs, prods)

        self.stdout.write(self.style.SUCCESS('\n✓ Test ma\'lumotlari muvaffaqiyatli yuklandi!'))
        self.stdout.write('─' * 48)
        self.stdout.write(f'  Foydalanuvchilar : {CustomUser.objects.count()} ta')
        self.stdout.write(f'  Kategoriyalar    : {Category.objects.count()} ta')
        self.stdout.write(f'  Mahsulotlar      : {Product.objects.count()} ta')
        self.stdout.write(f'  Mijozlar         : {Customer.objects.count()} ta')
        self.stdout.write(f'  Buyurtmalar      : {Order.objects.count()} ta')
        self.stdout.write('─' * 48)
        self.stdout.write('  Admin login  : admin / admin123')
        self.stdout.write('  Seller login : seller1 / seller123')
        self.stdout.write('─' * 48)

    def _create_users(self):
        self.stdout.write('Foydalanuvchilar yaratilmoqda...')

        # Superuser (admin)
        if not CustomUser.objects.filter(username='admin').exists():
            CustomUser.objects.create_superuser(
                username   = 'admin',
                password   = 'admin123',
                email      = 'admin@savdo.uz',
                first_name = 'Admin',
                last_name  = 'Tizim',
                role       = CustomUser.Role.ADMIN,
            )

        # Sotuvchilar
        for i, (uname, fname, lname) in enumerate([
            ('seller1', 'Alisher', 'Nazarov'),
            ('seller2', 'Barno',   'Tosheva'),
        ], 1):
            if not CustomUser.objects.filter(username=uname).exists():
                CustomUser.objects.create_user(
                    username   = uname,
                    password   = f'seller{i}23' if i == 1 else f'seller{i}23',
                    email      = f'{uname}@savdo.uz',
                    first_name = fname,
                    last_name  = lname,
                    role       = CustomUser.Role.SELLER,
                )

        # seller1 parolini to'g'ri qilamiz
        s = CustomUser.objects.get(username='seller1')
        s.set_password('seller123')
        s.save()

    def _create_categories(self):
        self.stdout.write('Kategoriyalar yaratilmoqda...')
        cats = {}
        for name, desc in CATEGORIES:
            cat, _ = Category.objects.get_or_create(name=name, defaults={'description': desc})
            cats[name] = cat
        return cats

    def _create_products(self, cats):
        self.stdout.write('Mahsulotlar yaratilmoqda...')
        prods = []
        for name, cat_name, price, stock, unit, sku in PRODUCTS:
            prod, _ = Product.objects.get_or_create(
                sku=sku,
                defaults={
                    'name'     : name,
                    'category' : cats[cat_name],
                    'price'    : Decimal(str(price)),
                    'stock'    : stock,
                    'unit'     : unit,
                    'is_active': True,
                }
            )
            prods.append(prod)
        return prods

    def _create_customers(self):
        self.stdout.write('Mijozlar yaratilmoqda...')
        custs = []
        for full_name, phone in CUSTOMERS:
            cust, _ = Customer.objects.get_or_create(
                phone=phone,
                defaults={'full_name': full_name}
            )
            custs.append(cust)
        return custs

    def _create_orders(self, custs, prods):
        self.stdout.write('Buyurtmalar yaratilmoqda...')

        seller1 = CustomUser.objects.get(username='seller1')
        seller2 = CustomUser.objects.get(username='seller2')
        sellers = [seller1, seller2]

        statuses = [
            ('completed', 'paid'),
            ('completed', 'paid'),
            ('completed', 'partial'),
            ('processing', 'partial'),
            ('processing', 'unpaid'),
            ('new', 'unpaid'),
            ('cancelled', 'unpaid'),
        ]

        for i in range(40):
            customer  = random.choice(custs)
            seller    = random.choice(sellers)
            st, pay   = random.choice(statuses)

            # Buyurtma sanasini so'nggi 60 kun ichida tasodifiy qilamiz
            days_ago  = random.randint(0, 60)
            created   = timezone.now() - timedelta(days=days_ago, hours=random.randint(0, 23))

            order = Order.objects.create(
                customer       = customer,
                created_by     = seller,
                status         = st,
                payment_status = pay,
            )
            # Buyurtma sanasini override qilamiz (test uchun)
            Order.objects.filter(pk=order.pk).update(created_at=created)

            # 1—4 ta mahsulot
            num_items  = random.randint(1, 4)
            chosen     = random.sample(prods, num_items)

            for prod in chosen:
                qty = random.randint(1, min(5, max(1, prod.stock // 4 or 1)))
                OrderItem.objects.create(
                    order      = order,
                    product    = prod,
                    quantity   = qty,
                    unit_price = prod.price,
                )
                if st != Order.Status.CANCELLED:
                    prod.reduce_stock(qty)
