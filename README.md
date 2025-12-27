# url-slice-django-fastapi

Hybrid Django + FastAPI URL shortener inspired by jawnchuks/url-slice.

Features
- Django for admin, users and ORM
- FastAPI for the JSON API and Swagger UI at `/api/docs`
- JWT authentication (tokens via Django REST Framework SimpleJWT)
- Short URL model with custom alias support, click count and last-clicked timestamp
- Redirect endpoint handled by Django (`/r/{code}`)
- Link expiry (optional)
- Docker + docker-compose with Postgres (default) and optional SQLite fallback via `DJANGO_DB_ENGINE`
- Development server uses Uvicorn to serve the combined ASGI app

Quickstart (Postgres)
1. Copy the files into a new directory or clone this repo.
2. Create `.env` (see `.env.example`) and set secrets (SECRET_KEY, DB credentials).
3. Build and run:
   - docker compose build
   - docker compose up
   The web service runs at http://localhost:8000
4. Create superuser (if not auto-created):
   - docker compose exec web python manage.py createsuperuser
5. Obtain JWT tokens:
   - POST /api/token/ with username/password (Django DRF SimpleJWT token endpoint)
6. Use Swagger UI at http://localhost:8000/api/docs

Quickstart (SQLite)
- To run with SQLite instead of Postgres, set `DJANGO_DB_ENGINE=sqlite` in `.env` and bring the web service up (no DB container needed).

Notes
- API endpoints are under `/api/` (FastAPI). Swagger UI at `/api/docs`.
- Redirect endpoint (public) is at `/r/{short_code}` and is implemented in Django so browsers get redirected immediately.
