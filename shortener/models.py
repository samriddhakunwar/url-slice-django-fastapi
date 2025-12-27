import string
import random
from django.db import models
from django.contrib.auth import get_user_model

def generate_code(k=6):
    alphabet = string.ascii_letters + string.digits
    return "".join(random.choice(alphabet) for _ in range(k))

class ShortURL(models.Model):
    original_url = models.URLField()
    short_code = models.CharField(max_length=64, unique=True, db_index=True)
    owner = models.ForeignKey(get_user_model(), on_delete=models.CASCADE, null=True, blank=True)
    clicks = models.PositiveIntegerField(default=0)
    last_clicked = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.short_code:
            code = generate_code()
            while ShortURL.objects.filter(short_code=code).exists():
                code = generate_code()
            self.short_code = code
        super().save(*args, **kwargs)

    def is_expired(self):
        from django.utils import timezone
        if self.expires_at and self.expires_at <= timezone.now():
            return True
        return False

    def __str__(self):
        return f"{self.short_code} -> {self.original_url}"
