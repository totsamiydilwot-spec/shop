# 🖤 MERIDIAN — E-Commerce Platformasi: To'liq Texnik Hujjat

---

## 1. Loyiha Nima?

**MERIDIAN** — bu O'zbekiston bozori uchun mo'ljallangan to'liq funksional **e-commerce (onlayn do'kon) platformasi**. U ikki qismdan iborat:

1. **Frontend (Xaridorlar sahifasi)** — oddiy xaridorlar mahsulotlarni ko'rishi, savatga qo'shishi, buyurtma berishi va profilini boshqarishi mumkin bo'lgan veb-sayt.
2. **Manager Panel (Administrator paneli)** — do'kon egasi yoki admin buyurtmalarni, mahsulotlarni, omborni, nasiyalarni, foydalanuvchilarni va boshqa hamma narsani boshqaradi.

Loyiha **Apple.com** dizayn uslubida qurilgan — minimalist, oq ranglar, yumshoq soyalar, glassmorphism va premium ko'rinish.

---

## 2. Ishlatilgan Texnologiyalar

### 2.1 Dasturlash Tillari

| Til | Qaerda ishlatilgan | Nima uchun |
|---|---|---|
| **Python 3.12** | Backend (server tomoni) | Asosiy backend tili. Django framework bilan ishlaydi |
| **HTML5** | Templatelar (sahifalar) | Veb-sahifalarning strukturasini (skeleti) yaratish uchun |
| **CSS3** | Dizayn (stillar) | Ranglar, joylashuv, animatsiyalar, glassmorphism effektlari |
| **JavaScript (ES6+)** | Frontend logika | AJAX so'rovlari, real-time qidiruv, sahifa yangilanmasdan ishlash |
| **SQL** | Ma'lumotlar bazasi | PostgreSQL bilan Django ORM orqali ishlaydi |
| **Bash** | Server skriptlari | `entrypoint.sh` — Docker konteyner ishga tushganda avtomatik migratsiya va serverni ishlatish |

### 2.2 Framework va Kutubxonalar

| Kutubxona | Versiya | Nima uchun kerak |
|---|---|---|
| **Django** | 6.0.3 | Asosiy **backend framework**. URL routing, template engine, ORM, admin panel, autentifikatsiya — hammasi shu bilan ishlaydi |
| **Django REST Framework** | 3.17.1 | **REST API** yaratish uchun. Mobil ilovalar yoki boshqa frontendlar uchun JSON ma'lumot qaytaradi |
| **django-cors-headers** | 4.9.0 | Boshqa domenlardan kelgan so'rovlarga ruxsat berish (masalan, mobil ilovadan `localhost:8000` ga API so'rov jo'natish) |
| **django-unfold** | 0.87.0 | Django admin panelini **zamonaviy, chiroyli** UI bilan almashtiradi. Standart admin qo'pol ko'rinadi, Unfold uni Apple-style qiladi |
| **Pillow** | 12.2.0 | **Rasm bilan ishlash** kutubxonasi. Mahsulot rasmlari, profil rasmlari va image upload/resize uchun zarur |
| **Faker** | 40.12.0 | **Soxta ma'lumotlar** yaratish. Test uchun foydalanuvchilar, mahsulotlar, buyurtmalar generatsiya qilish |
| **Gunicorn** | ≥21.2.0 | **Production web-server**. Django'ning o'z serveri faqat development uchun. Haqiqiy ishlatishda Gunicorn ishlaydi |
| **psycopg2-binary** | ≥2.9.9 | Python'dan **PostgreSQL** bazasiga ulanish drayveri |
| **dj-database-url** | ≥2.1.0 | `DATABASE_URL` environment variable'dan baza sozlamalarini o'qish. Docker bilan qulay ishlash uchun |
| **WhiteNoise** | ≥6.7.0 | Statik fayllarni (CSS, JS, rasmlar) **production**da Gunicorn orqali xizmat ko'rsatish. Nginx kerak emas |
| **pandas/numpy** | 3.0.2 / 2.4.4 | Ma'lumotlarni tahlil qilish va hisobot yaratish uchun (dashboard statistikalar) |

### 2.3 Infratuzilma (DevOps)

| Texnologiya | Nima uchun |
|---|---|
| **Docker** | Loyihani konteynerga joylash — har bir kompyuterda bir xil ishlashini ta'minlash |
| **Docker Compose** | Bir nechta konteyner (web + database) ni birgalikda boshqarish |
| **PostgreSQL 16** | Ishonchli, kuchli **relyatsion ma'lumotlar bazasi**. SQLite emas, chunki production uchun yaramaydi |
| **Git** | Versiya nazorati. Kodning har bir o'zgarishini saqlash va kuzatish |

---

## 3. Arxitektura: Loyiha Qanday Qurilgan?

Loyiha **Django MTVs (Model-Template-View)** arxitekturasidan foydalanadi:

```mermaid
graph LR
    A[Foydalanuvchi Brauzeri] -->|HTTP Request| B[Django URLs Router]
    B --> C[Views - Biznes Logika]
    C --> D[Models - Ma'lumotlar Bazasi]
    C --> E[Templates - HTML Sahifalar]
    E --> A
    C -->|AJAX| F[JSON Response]
    F --> A
```

- **Model** = Ma'lumotlar bazasi strukturasi (jadvallar)
- **Template** = HTML sahifalar (foydalanuvchi ko'radi)
- **View** = Logika (qaysi sahifani ko'rsatish, qanday ma'lumot olish)

### AJAX Pattern (Sahifa yangilanmasdan ishlash)

Loyihaning eng muhim texnik xususiyati — **Partial Template + Fetch API** kombinatsiyasi:

```
┌─ Foydalanuvchi qidiruv yozadi ─┐
│                                 │
│  JavaScript: fetch('/url/', {   │
│    headers: {                   │
│      'X-Requested-With':        │
│        'XMLHttpRequest'         │
│    }                            │
│  })                             │
│                                 │
│  Django View tekshiradi:        │
│  if AJAX? → JSON qaytaradi      │
│  if Oddiy? → To'liq HTML        │
│                                 │
│  JavaScript: tbody.innerHTML =  │
│    data.html  ← Faqat jadval    │
│    yangilanadi                   │
└─────────────────────────────────┘
```

---

## 4. Django Ilovalar (Apps) Tuzilishi

Loyiha **8 ta Django app**dan tashkil topgan. Har biri o'z vazifasiga javobgar:

### 4.1 `apps/accounts` — Foydalanuvchilar Tizimi
**Vazifasi:** Ro'yxatdan o'tish, tizimga kirish, profil boshqarish, manzillar

| Model | Tavsif |
|---|---|
| `CustomUser` | Django'ning `AbstractUser` modelidan kengaytirilgan. `user_type` (xaridor/sotuvchi/admin), `account_status`, `lifetime_value`, `loyalty_points` maydonlari qo'shilgan |
| `Address` | Foydalanuvchi manzillari (yetkazib berish va to'lov uchun). Shahar, viloyat, ko'cha, pochta indeksi |
| `SiteSettings` | Singleton — sayt nomi, domen, kontakt, ijtimoiy tarmoqlar. Butun saytda bitta |
| `PasswordResetToken` | Parolni tiklash uchun tokenlar |
| `EmailVerificationToken` | Email tasdiqlash uchun tokenlar |
| `UserSession` | Foydalanuvchi sessiyalarini kuzatish (IP, qurilma, vaqt) |

### 4.2 `apps/catalog` — Mahsulotlar Katalogi
**Vazifasi:** Mahsulotlar, kategoriyalar, brendlar, variantlar, rasmlar, wishlist

| Model | Tavsif |
|---|---|
| `HeroSection` | Bosh sahifaning yuqori qismi (hero banner) — admin paneldan boshqariladi |
| `Category` | Kategoriyalar (ierarxik — parent/child). iPhone → Aksessuarlar kabi |
| `Brand` | Brendlar (Apple, Samsung, va boshqalar) |
| `Product` | Asosiy mahsulot: nom, narx, SKU, status, reyting, sotuvlar soni |
| `ProductVariant` | Mahsulot variantlari (rang, xotira hajmi). Har birida alohida narx va zaxira |
| `ProductImage` | Mahsulot rasmlari (asosiy + qo'shimcha) |
| `ProductAttribute` | Kategoriyaga xos atributlar (masalan: Ekran o'lchami) |
| `ProductAttributeValue` | Atribut qiymatlari (masalan: 6.1 dyuym) |
| `Tag` / `ProductTag` | Teglar (masalan: #yangi, #aksiya) |
| `Wishlist` | Foydalanuvching sevimli mahsulotlari |
| `ProductQuestion` | Mahsulot haqida savollar |

### 4.3 `apps/orders` — Buyurtmalar
**Vazifasi:** Savat, checkout, buyurtma yaratish, to'lov kuzatish

| Model | Tavsif |
|---|---|
| `Order` | Buyurtma: raqam (`ORD-xxx` / `CRD-xxx`), status (kutilmoqda → yetkazildi), to'lov holati, nasiya muddati |
| `OrderItem` | Buyurtmadagi har bir mahsulot: miqdor, narx, jami |
| `ShoppingCart` | Savat (xarid oldidan vaqtinchalik) |
| `PaymentTransaction` | To'lov tranzaksiyalari (qisman to'lov, to'liq, qaytarish) |

### 4.4 `apps/warehouse` — Ombor Boshqaruvi
**Vazifasi:** Zaxira nazorati, ombor yuritish

| Model | Tavsif |
|---|---|
| `Warehouse` | Fizik omborlar (nom, manzil, telefon) |
| `Inventory` | Har bir mahsulotning har bir ombordagi miqdori |
| `InventoryMovement` | Harakat tarixi (kirim, chiqim, tuzatish, qaytarish, zarar) |

### 4.5 `apps/reviews` — Sharhlar
**Vazifasi:** Mahsulotga sharh va baho qo'yish

| Model | Tavsif |
|---|---|
| `Review` | Sharh: baho (1-5 yulduz), matn, tasdiqlash holati |
| `ReviewImage` | Sharhga biriktilgan rasmlar |
| `ReviewReaction` | Sharh foydali/foydasiz reaksiyalari |

### 4.6 `apps/returns` — Qaytarishlar
| Model | Tavsif |
|---|---|
| `Return` | Qaytarish so'rovi: status, qaytarilgan pul |
| `ReturnItem` | Qaytarilayotgan alohida mahsulotlar |

### 4.7 `apps/suppliers` — Yetkazib Beruvchilar
| Model | Tavsif |
|---|---|
| `Supplier` | Yetkazib beruvchi kompaniyalar |
| `PurchaseOrder` | Yetkazib beruvchidan xarid buyurtmasi |
| `PurchaseOrderItem` | Xarid buyurtmasidagi mahsulotlar |

### 4.8 `apps/manager` — Administrator Paneli
**Vazifasi:** Butun do'konni boshqarish. O'zining modeli yo'q — boshqa app'larning modellaridan foydalanadi.

| Fayl | Tavsif |
|---|---|
| `views.py` (48KB!) | Loyihadagi eng katta fayl. Dashboard, buyurtmalar, mahsulotlar, nasiyalar, ombor, foydalanuvchilar — hammasi shu yerda |
| `forms.py` | Mahsulot qo'shish/tahrirlash formasi |
| `urls.py` | 20+ ta URL route (sahifa) |

---

## 5. Barcha Sahifalar Ro'yxati

### 5.1 Frontend Sahifalar (Xaridorlar ko'radi)

| # | Sahifa | URL | Template | Tavsif |
|---|---|---|---|---|
| 1 | **Bosh sahifa** | `/` | `home.html` | Hero banner, kategoriyalar, mashhur mahsulotlar |
| 2 | **Mahsulotlar ro'yxati** | `/products/` | `catalog/product_list.html` | Barcha mahsulotlar, filtrlar, tartiblash |
| 3 | **Mahsulot tafsiloti** | `/products/<slug>/` | `catalog/product_detail.html` | Rasmlar galereyasi, narx, variantlar, sharhlar, savatga qo'shish |
| 4 | **Savat** | `/cart/` | `orders/cart.html` | Tanlangan mahsulotlar, miqdor o'zgartirish, o'chirish |
| 5 | **Checkout** | `/checkout/` | `orders/checkout.html` | Yetkazish manzili, to'lov usuli, buyurtma tasdiqlash |
| 6 | **Buyurtmalar tarixi** | `/orders/` | `orders/order_list.html` | Barcha buyurtmalar va ularning holatlari |
| 7 | **Buyurtma tafsiloti** | `/orders/<id>/` | `orders/order_detail.html` | Bitta buyurtmaning to'liq ma'lumoti |
| 8 | **Chek chop etish** | `/orders/<id>/receipt/` | `orders/receipt_print.html` | Bosib chiqarish uchun formatlangan chek |
| 9 | **Ro'yxatdan o'tish** | `/auth/register/` | `accounts/register.html` | Yangi foydalanuvchi yaratish |
| 10 | **Tizimga kirish** | `/auth/login/` | `accounts/login.html` | Login forma |
| 11 | **Profil** | `/profile/` | `accounts/profile.html` | Shaxsiy ma'lumotlar, manzillar, buyurtmalar, wishlist |

### 5.2 Manager Panel Sahifalari (Faqat admin ko'radi)

| # | Sahifa | URL | Template | Tavsif |
|---|---|---|---|---|
| 12 | **Dashboard** | `/manager/` | `manager/dashboard.html` | Statistikalar, grafiklar, oxirgi buyurtmalar |
| 13 | **Buyurtmalar** | `/manager/orders/` | `manager/order_list.html` | Barcha buyurtmalar jadvali, status filtrlari |
| 14 | **Buyurtma tafsiloti** | `/manager/orders/<id>/` | `manager/order_detail.html` | Status stepper, to'lov, manzil tahrirlash |
| 15 | **Nasiyalar** | `/manager/credits/` | `manager/credit_list.html` | Nasiya buyurtmalar, metrikalar, AJAX filtr |
| 16 | **Nasiya qo'shish** | `/manager/credits/add/` | `manager/credit_form.html` | Yangi nasiya yaratish formasi |
| 17 | **Mahsulotlar** | `/manager/products/` | `manager/product_list.html` | Mahsulotlar jadvali, qidiruv, AJAX filtr |
| 18 | **Mahsulot qo'shish** | `/manager/products/add/` | `manager/product_form.html` | Mahsulot yaratish (rasm cropper bilan) |
| 19 | **Mahsulot tahrirlash** | `/manager/products/<id>/edit/` | `manager/product_form.html` | Mavjud mahsulotni o'zgartirish |
| 20 | **Ombor (Zaxira)** | `/manager/inventory/` | `manager/inventory_list.html` | Ombordagi barcha mahsulotlar, AJAX qidiruv |
| 21 | **Foydalanuvchilar** | `/manager/users/` | `manager/user_list.html` | Barcha foydalanuvchilar, bloklash/faollash |
| 22 | **Foydalanuvchi tafsiloti** | `/manager/users/<id>/` | `manager/user_detail.html` | Bitta foydalanuvchining to'liq profili |
| 23 | **Bosh sahifa sozlamalari** | `/manager/storefront/` | `manager/storefront_settings.html` | Hero qism matni va rasmini o'zgartirish |
| 24 | **Kategoriyalar** | `/manager/categories/` | `manager/category_list.html` | Kategoriyalar ro'yxati |
| 25 | **Kategoriya qo'shish/tahrirlash** | `/manager/categories/add/` | `manager/category_form.html` | Yangi kategoriya yaratish |

### 5.3 REST API Endpointlari

| Endpoint | Method | Tavsif |
|---|---|---|
| `/api/auth/register/` | POST | Ro'yxatdan o'tish |
| `/api/users/me/` | GET/PUT | Profil olish/yangilash |
| `/api/addresses/` | GET/POST | Manzillar |
| `/api/categories/` | GET | Kategoriyalar ro'yxati |
| `/api/brands/` | GET | Brendlar ro'yxati |
| `/api/products/` | GET | Mahsulotlar ro'yxati |
| `/api/products/<slug>/` | GET | Mahsulot tafsiloti |
| `/api/wishlist/` | GET/POST | Sevimlilar |
| `/api/orders/` | GET | Buyurtmalar |
| `/api/cart/` | GET | Savat |

> **Jami:** 25 ta veb-sahifa + 10 ta API endpoint = **35 ta route**

---

## 6. Fayllar Tuzilishi (Joylashuvi)

```
meridian/
├── 📁 apps/                          # Django ilovalar
│   ├── 📁 accounts/                  # Foydalanuvchilar tizimi
│   │   ├── models.py                 # CustomUser, Address, SiteSettings ...
│   │   ├── views.py                  # Login, Register, Profile
│   │   ├── urls.py                   # API + Template URL'lar
│   │   ├── serializers.py            # DRF uchun JSON serializer'lar
│   │   ├── admin.py                  # Django admin registratsiya
│   │   ├── decorators.py             # @admin_required va boshqa dekoratorlar
│   │   └── context_processors.py     # Butun saytga SiteSettings uzatish
│   │
│   ├── 📁 catalog/                   # Mahsulotlar, kategoriyalar, brendlar
│   │   ├── models.py                 # Product, Category, Brand, Variant ...
│   │   ├── views.py                  # Home, Product list, Detail
│   │   ├── signals.py                # Avtomatik thumbnail yaratish
│   │   └── management/commands/      # Soxta ma'lumot yaratish buyruqlari
│   │
│   ├── 📁 orders/                    # Buyurtmalar, savat, to'lovlar
│   │   ├── models.py                 # Order, OrderItem, ShoppingCart
│   │   └── views.py                  # Cart, Checkout, Order detail
│   │
│   ├── 📁 manager/                   # ⭐ Admin boshqaruv paneli
│   │   ├── views.py (48KB)           # Eng katta fayl — barcha dashboard'lar
│   │   ├── forms.py                  # Mahsulot formasi (ImageField bilan)
│   │   └── urls.py                   # 20+ ta admin route
│   │
│   ├── 📁 warehouse/                 # Ombor boshqaruvi
│   │   └── models.py                 # Warehouse, Inventory, Movement
│   │
│   ├── 📁 reviews/                   # Sharhlar tizimi
│   │   └── models.py                 # Review, ReviewImage, Reaction
│   │
│   ├── 📁 returns/                   # Qaytarishlar
│   │   └── models.py                 # Return, ReturnItem
│   │
│   └── 📁 suppliers/                 # Yetkazib beruvchilar
│       └── models.py                 # Supplier, PurchaseOrder
│
├── 📁 ecommerce/                     # Django loyiha konfiguratsiyasi
│   ├── settings.py                   # Asosiy sozlamalar
│   ├── urls.py                       # Bosh URL router
│   └── wsgi.py                       # Production entry point
│
├── 📁 templates/                     # HTML templatelar
│   ├── base.html                     # Asosiy Frontend shablon (39KB)
│   ├── home.html                     # Bosh sahifa (36KB)
│   ├── 📁 accounts/                  # Login, Register, Profile
│   ├── 📁 catalog/                   # Mahsulotlar sahifalari
│   ├── 📁 orders/                    # Savat, Checkout, Buyurtmalar
│   └── 📁 manager/                   # ⭐ Admin panel sahifalari
│       ├── base_manager.html         # Admin sidebar + topbar shablon
│       ├── dashboard.html            # Asosiy dashboard
│       ├── *_list.html               # Ro'yxat sahifalari
│       ├── *_partial.html            # AJAX uchun jadval qismi
│       └── includes/
│           └── image_cropper.html    # Rasm kesish komponenti
│
├── 📁 static/                        # Statik fayllar
│   ├── css/                          # Stillar
│   ├── js/                           # JavaScript
│   └── images/                       # Rasmlar
│
├── 📁 media/                         # Foydalanuvchi yuklagan fayllar
│   ├── products/                     # Mahsulot rasmlari
│   ├── profiles/                     # Profil rasmlari
│   └── hero/                         # Hero banner rasmi
│
├── Dockerfile                        # Docker image yaratish
├── docker-compose.yml                # Web + PostgreSQL konteynerlari
├── entrypoint.sh                     # Avtomatik migrate + collectstatic
├── requirements.txt                  # Python kutubxonalari
├── manage.py                         # Django CLI
└── db.sqlite3                        # Lokal development bazasi
```

---

## 7. Ma'lumotlar Bazasi Diagrammasi

```mermaid
erDiagram
    CustomUser ||--o{ Address : "has many"
    CustomUser ||--o{ Order : "places"
    CustomUser ||--o{ ShoppingCart : "has cart"
    CustomUser ||--o{ Review : "writes"
    CustomUser ||--o{ Wishlist : "saves"

    Category ||--o{ Product : "contains"
    Brand ||--o{ Product : "makes"
    Product ||--o{ ProductVariant : "has variants"
    Product ||--o{ ProductImage : "has images"
    Product ||--o{ Inventory : "stored in"

    Order ||--o{ OrderItem : "contains"
    Order ||--o{ PaymentTransaction : "paid via"
    OrderItem }o--|| Product : "references"

    Warehouse ||--o{ Inventory : "stores"
    Inventory ||--o{ InventoryMovement : "tracks"

    Supplier ||--o{ PurchaseOrder : "receives"
    PurchaseOrder ||--o{ PurchaseOrderItem : "contains"
```

**Jami:** 25+ ta jadval (table) ma'lumotlar bazasida.

---

## 8. Asosiy Dizayn Tamoyillari

### Apple-Style UI
- **Shrift:** Inter (Google Fonts) — Apple'ning San Francisco shriftiga yaqin
- **Ranglar:**
  - Fon: `#f5f5f7` (och kulrang)
  - Matn: `#1d1d1f` (deyarli qora)
  - Accent: `#0071e3` (Apple ko'k)
  - Xavf: `#ff3b30` (qizil)
  - Muvaffaqiyat: `#34c759` (yashil)
- **Burchaklar:** 14px-20px radius
- **Soyalar:** `box-shadow: 0 4px 24px rgba(0,0,0,0.03)`
- **Effektlar:** `backdrop-filter: blur(40px)` — glassmorphism

### AJAX Real-Time Pattern
```
Foydalanuvchi yozadi → 400ms kutadi (debounce)
→ fetch() → JSON javob → faqat <tbody> yangilanadi
→ Badges (raqamlar) ham yangilanadi
→ URL pushState bilan o'zgaradi (lekin sahifa YANGILANMAYDI)
```

---

## 9. Loyihani Ishga Tushirish

### Docker bilan (production-style):
```bash
docker-compose up --build -d    # Barcha konteynerlarni ishga tushirish
# web → http://localhost:8000
# PostgreSQL → localhost:5432
```

### Lokal (development):
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

---

## 10. Xulosa: Raqamlarda

| Ko'rsatkich | Qiymat |
|---|---|
| **Django app'lar** | 8 ta |
| **Database modellari** | 25+ |
| **Veb-sahifalar** | 25 ta |
| **REST API endpointlari** | 10 ta |
| **HTML template fayllari** | 30+ |
| **Partial (AJAX) templatelar** | 6 ta |
| **Python kutubxonalari** | 17 ta |
| **Umumiy backend kod** | ~100KB+ |
| **Umumiy template kod** | ~500KB+ |
| **Dizayn uslubi** | Apple-style glassmorphism |
| **Ma'lumotlar bazasi** | PostgreSQL 16 |
| **Konteynerizatsiya** | Docker + Docker Compose |
| **Veb-server** | Gunicorn (production) |
