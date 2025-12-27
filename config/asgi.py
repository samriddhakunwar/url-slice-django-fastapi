import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django
django.setup()

from django.core.asgi import get_asgi_application
from fastapi import FastAPI
from starlette.applications import Starlette
from starlette.routing import Mount
from shortener.api import get_api_router

fastapi_app = FastAPI(title="URL Slice API", docs_url="/docs", openapi_url="/openapi.json")
fastapi_app.include_router(get_api_router(), prefix="")

django_asgi_app = get_asgi_application()

app = Starlette(debug=True, routes=[
    Mount("/api", app=fastapi_app),
    Mount("/", app=django_asgi_app),
])
application = app
