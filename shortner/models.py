from django.db import models
from django.utils import timezone


class ShortURL(models.Model):
    original_url = models.URLField(max_length=2048)
    short_url = models.CharField(max_length=32, unique=True, db_index=True)
    clicks = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.short_url} -> {self.original_url}"
