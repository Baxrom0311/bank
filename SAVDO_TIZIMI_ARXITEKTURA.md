# Savdo va Mijozlar Buyurtmalarini Hisobga Olish Tizimi
## To'liq Arxitektura Hujjati

---

## 1. Loyiha Haqida Umumiy Ma'lumot

| Parametr | Qiymat |
|---|---|
| Loyiha nomi | Savdo Tizimi |
| Backend | Django 4.x (Python) |
| Frontend | Django Templates + Bootstrap 5 |
| Ma'lumotlar bazasi | PostgreSQL |
| Auth | Django Auth + JWT (djangorestframework-simplejwt) |
| API | Django REST Framework |

---

## 2. Papka Tuzilmasi

```
savdo_tizimi/
├── config/
│   ├── settings.py          ← asosiy sozlamalar
│   ├── urls.py              ← bosh URL marshrutlar
│   ├── wsgi.py
│   └── asgi.py
│
├── apps/
│   ├── accounts/            ← foydalanuvchilar, login, JWT
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── serializers.py
│   │   └── urls.py
│   │
│   ├── products/            ← mahsulotlar va kategoriyalar
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── serializers.py
│   │   └── urls.py
│   │
│   ├── customers/           ← mijozlar ma'lumotlari
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── serializers.py
│   │   └── urls.py
│   │
│   ├── orders/              ← buyurtmalar va buyurtma elementlari
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── serializers.py
│   │   └── urls.py
│   │
│   └── reports/             ← hisobotlar va statistika
│       ├── views.py
│       └── urls.py
│
├── templates/               ← HTML shablonlar
│   ├── base.html
│   ├── dashboard.html
│   ├── products/
│   ├── orders/
│   └── customers/
│
├── static/                  ← CSS, JS, rasmlar
│   ├── css/
│   └── js/
│
├── requirements.txt
├── manage.py
└── .env                     ← maxfiy kalitlar (git ga qo'shilmaydi)
```

---

## 3. Ma'lumotlar Bazasi Modellari (ERD)

### 3.1 accounts — Foydalanuvchilar

```
CustomUser
├── id (PK)
├── username
├── email
├── password
├── role  →  [admin, seller, viewer]
├── is_active
├── created_at
└── updated_at
```

### 3.2 products — Mahsulotlar

```
Category
├── id (PK)
├── name
└── description

Product
├── id (PK)
├── category_id (FK → Category)
├── name
├── sku          ← unikal mahsulot kodi
├── price        ← narx
├── stock        ← qoldiq miqdori
├── unit         ← [dona, kg, litr, metr]
├── is_active
├── created_at
└── updated_at
```

### 3.3 customers — Mijozlar

```
Customer
├── id (PK)
├── full_name
├── phone
├── email
├── address
├── created_at
└── updated_at
```

### 3.4 orders — Buyurtmalar

```
Order
├── id (PK)
├── customer_id (FK → Customer)
├── created_by (FK → CustomUser)
├── status  →  [new, processing, completed, cancelled]
├── payment_status  →  [unpaid, partial, paid]
├── total_amount    ← avtomatik hisoblanadi
├── note
├── created_at
└── updated_at

OrderItem
├── id (PK)
├── order_id (FK → Order)
├── product_id (FK → Product)
├── quantity
├── unit_price   ← buyurtma vaqtidagi narx (o'zgarmaydi)
└── subtotal     ← quantity × unit_price
```

---

## 4. API Endpointlar

### Authentication
| Method | URL | Tavsif |
|---|---|---|
| POST | /api/auth/login/ | Tizimga kirish, JWT token olish |
| POST | /api/auth/logout/ | Chiqish |
| POST | /api/auth/refresh/ | Tokenni yangilash |

### Mahsulotlar
| Method | URL | Tavsif |
|---|---|---|
| GET | /api/products/ | Barcha mahsulotlar ro'yxati |
| POST | /api/products/ | Yangi mahsulot qo'shish |
| GET | /api/products/{id}/ | Bitta mahsulot |
| PUT | /api/products/{id}/ | Mahsulotni tahrirlash |
| DELETE | /api/products/{id}/ | O'chirish |
| GET | /api/categories/ | Kategoriyalar |

### Mijozlar
| Method | URL | Tavsif |
|---|---|---|
| GET | /api/customers/ | Mijozlar ro'yxati |
| POST | /api/customers/ | Yangi mijoz |
| GET | /api/customers/{id}/ | Bitta mijoz |
| PUT | /api/customers/{id}/ | Tahrirlash |

### Buyurtmalar
| Method | URL | Tavsif |
|---|---|---|
| GET | /api/orders/ | Barcha buyurtmalar |
| POST | /api/orders/ | Yangi buyurtma yaratish |
| GET | /api/orders/{id}/ | Bitta buyurtma (items bilan) |
| PATCH | /api/orders/{id}/status/ | Status o'zgartirish |
| DELETE | /api/orders/{id}/ | Bekor qilish |

### Hisobotlar
| Method | URL | Tavsif |
|---|---|---|
| GET | /api/reports/sales/ | Savdo hisoboti (davr bo'yicha) |
| GET | /api/reports/top-products/ | Eng ko'p sotilgan mahsulotlar |
| GET | /api/reports/top-customers/ | Eng faol mijozlar |
| GET | /api/reports/stock/ | Qoldiq hisoboti |

---

## 5. Texnologiyalar Stack

### Backend
- **Django 4.2** — asosiy freymvork
- **Django REST Framework** — API
- **djangorestframework-simplejwt** — JWT autentifikatsiya
- **django-filter** — filtrlash
- **django-cors-headers** — CORS

### Ma'lumotlar Bazasi
- **PostgreSQL 15** — asosiy baza
- **psycopg2** — Python adapteri

### DevOps (keyinchalik)
- **Docker + Docker Compose** — konteynerizatsiya
- **Nginx** — veb-server
- **Gunicorn** — WSGI server

---

## 6. O'rnatish va Ishga Tushirish

```bash
# 1. Repository klonlash
git clone <repo-url>
cd savdo_tizimi

# 2. Virtual muhit yaratish
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# 3. Kutubxonalar o'rnatish
pip install -r requirements.txt

# 4. .env fayl yaratish
cp .env.example .env
# .env faylini tahrirlash (DB parol, SECRET_KEY)

# 5. Migratsiyalar
python manage.py makemigrations
python manage.py migrate

# 6. Superuser yaratish
python manage.py createsuperuser

# 7. Ishga tushirish
python manage.py runserver
```

---

## 7. requirements.txt

```
Django==4.2.9
djangorestframework==3.14.0
djangorestframework-simplejwt==5.3.1
django-cors-headers==4.3.1
django-filter==23.5
psycopg2-binary==2.9.9
python-decouple==3.8
Pillow==10.2.0
```

---

## 8. Rivojlanish Bosqichlari

| Bosqich | Vazifalar | Davomiylik |
|---|---|---|
| **1-bosqich** | Loyiha setup, DB modellari, migratsiyalar | 2-3 kun |
| **2-bosqich** | Auth tizimi (login, JWT, ruxsatlar) | 1-2 kun |
| **3-bosqich** | Mahsulotlar va kategoriyalar API + UI | 2-3 kun |
| **4-bosqich** | Mijozlar moduli | 1-2 kun |
| **5-bosqich** | Buyurtmalar moduli (eng murakkab) | 3-4 kun |
| **6-bosqich** | Hisobotlar va dashboard | 2-3 kun |
| **7-bosqich** | Test va deploy | 2-3 kun |

---

## 9. Xavfsizlik

- JWT token muddati: **access = 1 soat**, **refresh = 7 kun**
- Barcha API endpointlar autentifikatsiya talab qiladi (`IsAuthenticated`)
- Admin panelga faqat `role=admin` foydalanuvchilar kira oladi
- SQL injection: Django ORM orqali himoyalangan
- CSRF: DRF SessionAuthentication uchun avtomatik
- .env fayl `.gitignore` ga qo'shiladi
