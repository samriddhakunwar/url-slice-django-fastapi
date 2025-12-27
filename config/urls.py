from django.contrib import admin
from django.urls import path, include
from shortener import urls as short_urls

urlpatterns = [
    path("admin/", admin.site.urls),
    path("r/", include(short_urls)),
    path("api/token/", include("shortener.django_auth_urls")),
]
