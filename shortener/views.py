from django.shortcuts import get_object_or_404, redirect
from django.utils import timezone
from django.http import Http404
from .models import ShortURL

def redirect_short_url(request, code):
    obj = get_object_or_404(ShortURL, short_code=code)
    if obj.is_expired():
        raise Http404("This short link has expired.")
    obj.clicks = obj.clicks + 1
    obj.last_clicked = timezone.now()
    obj.save(update_fields=["clicks", "last_clicked"])
    return redirect(obj.original_url)
