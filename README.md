# VESNA Django

VESNA KIDS uchun Django + DRF backend: harflar, 41 o'yin, matematika mavzulari, karra jadvallari va progress.

## Run

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements/dev.txt
copy .env.example .env
python manage.py migrate
python manage.py seed_initial_data
python manage.py ensure_admin
python manage.py runserver
```

Tekshiruv:

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
```

## API

- `/api/v1/content/letters/`
- `/api/v1/games/`
- `/api/v1/games/categories/`
- `/api/v1/math/topics/`
- `/api/v1/math/multiplication/?n=2`
- `/api/v1/progress/me/?session_key=...`
- `/api/v1/progress/results/`

## Frontend

`templates/base.html` faqat `static/css/main.css` va `static/js/main.js` ni yuklaydi. Vite manbasi `promax-2/` da; build qilingach, `dist/assets/*`, `dist/sw.js` va `dist/manifest.webmanifest` `vesna-django/static/` ga nusxalanadi.

## Deploy

`render.yaml` Render Free web service uchun. Build jarayonida migrate, seed va admin yaratiladi. `REDIS_URL` berilmasa `LocMemCache` ishlatiladi.

## VESNA hisoblari

Lokal rejimda Django’ni `python manage.py migrate` va `python manage.py runserver 127.0.0.1:4312 --settings=config.settings.dev` bilan ishga tushiring. Ro‘yxatdan o‘tish va kirish `/hisob/` orqali ishlaydi. Hisob ochish uchun taxallus va parol yetarli. Admin Django’ning `Kirish va ruxsatlar → Foydalanuvchilar` bo‘limidan hisoblarni qo‘shadi, tahrirlaydi, faolligini o‘zgartiradi yoki o‘chiradi. Zarur bo‘lsa, admin hisobini `python manage.py createsuperuser` bilan yarating.

Render’da avval doimiy PostgreSQL manzilini `DATABASE_URL` ga kiriting, keyin `VESNA_ACCOUNTS_ENABLED=1` belgilang. Render build buyrug‘ida `python manage.py prepare_account_storage` migratsiyadan oldin ishlaydi. Django faqat `vesna_app` sxemasidan TLS orqali foydalanadi va amaldagi `ensure_admin` buyrug‘i shu sxemada bajariladi. Supabase’da IPv4 uchun Session pooler manzilidan foydalaning va VESNA bazasining Data API’sini o‘chiring. Ushbu sahifalar ishlab chiqarish rejimida faqat PostgreSQL ulanganida ochiladi. Statik VESNA’ga havola chiqarish uchun uning Render servisidagi `VITE_VESNA_ACCOUNTS_URL` qiymatini `https://vesna-org.onrender.com/hisob/` qilib, saytni qayta yig‘ing. Parol yoki baza manzilini statik sayt sozlamasiga kiritmang.
