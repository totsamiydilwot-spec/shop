# MERIDIAN E-Commerce 🍏

Zamonaviy, tezkor va xavfsiz onlayn do'kon platformasi. MERIDIAN loyihasi **Apple HIG (Human Interface Guidelines)** standartlari asosida yaratilgan, minimalist va premium UI/UX interfeysiga ega. 

![MERIDIAN E-Commerce Banner](docs/assets/hero.png)

## 🌟 Imkoniyatlar (Features)

*   **Premium Mijoz Tizimi (Storefront):** Apple uslubidagi shaffoflik (glassmorphism), nozik soyalar (soft shadows), zamonaviy tipografiya va silliq mikro-animatsiyalar.
*   **Menejer Paneli (Storefront CMS):** Mijozlar ko'radigan barcha qismlarni (Bosh sahifa banneri, Kategoriyalar, Mahsulotlar) boshqarish tizimi.
*   **Ajoyib Rasm Yuklash (Image Cropper):** Formalarga rasmlarni *Drag & Drop* orqali yuklash, hamda **Cropper.js** yordamida bir xil standartga solish (Masalan, mahsulotlar uchun 1:1 kvadrat qirqish majburiyligi).
*   **To'liq Dockerizatsiya:** Dastur PostgreSQL bazasi va Gunicorn serveri bilan birgalikda to'liq Docker muhitiga o'ralgan bo'lib, istalgan serverga bitta tugma orqali o'rnatiladi.

## 🛠 Texnologiyalar (Tech Stack)

*   **Backend:** Python 3.12, Django 6.0, Django REST Framework
*   **Ma'lumotlar Bazasi:** PostgreSQL 16 (Production) / SQLite (Development)
*   **Frontend HTML/CSS:** Django Templates, Vanilla CSS, Vanilla JS
*   **Kutubxonalar:** Cropper.js
*   **Infratuzilma:** Docker, Docker Compose, Gunicorn

---

## 🚀 O'rnatish va Ishga Tushirish (Quick Start)

Loyiha kompyuteringiz yoki serveringizda ishlashi uchun [Docker](https://www.docker.com/) va **Docker Compose** o'rnatilgan bo'lishi kerak.

### 1. Repozitoriyani ko'chirib olish

```bash
git clone https://github.com/Kirito514/e-commerce.git
cd e-commerce
```

### 2. Docker bilan loyihani ko'tarish

Birinchi marta yuklaganda yoki kutubxonalarga o'zgartirish kiritilganda imidjlarni qurish (build) kerak bo'ladi.

```bash
docker-compose up -d --build
```
Dastur avtomatik ravishda barcha kutubxonalarni o'rnatadi, migratsiyalarni yurgizadi va port `8000` ga xizmat ko'rsatishni boshlaydi.

### 3. Asosiy Ma'lumotlarni o'rnatish (Ixtiyoriy)

Agar sizda oldindan saqlab qo'yilgan `datadump.json` (SQLite ma'lumotlari yozilgan fayl) bazasi bo'lsa, uni quyidagi buyruq orqali PostgreSQL ga yuklashingiz mumkin:

```bash
docker-compose exec web python manage.py loaddata datadump.json
```

---

## 💻 Dasturdan Foydalanish

*   **Asosiy Do'kon:** `http://localhost:8000/`
*   **Menejer Boshqaruv Paneli:** `http://localhost:8000/manager/`

Menejer paneliga kirish uchun faqat ruxsat etilgan admin yoki shtatdagi xodim akkauntidan foydalanish lozim.

## 📁 Fayllar Strukturasi
```text
e-commerce/
├── apps/               # Barcha Django app'lar (accounts, catalog, manager, orders, ...)
├── core/               
├── ecommerce/          # Asosiy Django sozlamalari yotgan papka (settings.py)
├── media/              # Foydalanuvchilar yuklagan rasmlar
├── static/             # CSS / JS / Ikonkalar (Lokal)
├── templates/          # HTML shablonlari
├── Dockerfile          # Django imidji uchun sozlamalar
├── docker-compose.yml  # Dastur + Ma'lumotlar bazasi orkestratsiyasi
├── entrypoint.sh       # Docker konteyneri yonganida ishlaydigan skript
└── requirements.txt    # Python kutubxonalari ro'yxati
```

## 👨‍💻 Mualliflar

* **Kirito514** - Asosiy ishlab chiquvchi
