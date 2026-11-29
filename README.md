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
