from django.contrib import admin

from .models import ShortURL


@admin.register(ShortURL)
class ShortURLAdmin(admin.ModelAdmin):
    list_display = ("short_url", "original_url", "clicks", "created_at")
    search_fields = ("short_url", "original_url")
    readonly_fields = ("clicks", "created_at")
