import json

from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.db.models import F
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_POST

from .models import ShortURL
from .utils import generate_short_code, normalize_and_validate_url, validate_custom_alias


def _create_or_get_short_url(raw_url: str, raw_alias: str = "") -> tuple[ShortURL, bool]:
    """Validate input and return (ShortURL instance, created flag)."""
    long_url = normalize_and_validate_url(raw_url)
    custom_alias = validate_custom_alias(raw_alias)

    if custom_alias:
        existing_alias = ShortURL.objects.filter(short_url=custom_alias).first()
        if existing_alias:
            raise ValidationError(f"Alias '{custom_alias}' is already in use.")
        try:
            entry = ShortURL.objects.create(original_url=long_url, short_url=custom_alias)
            return entry, True
        except IntegrityError as exc:
            raise ValidationError(f"Alias '{custom_alias}' is already in use.") from exc

    existing_url = ShortURL.objects.filter(original_url=long_url).first()
    if existing_url:
        return existing_url, False

    for _ in range(10):
        code = generate_short_code(6)
        try:
            entry = ShortURL.objects.create(original_url=long_url, short_url=code)
            return entry, True
        except IntegrityError:
            continue

    raise ValidationError("Could not generate a unique short code. Please try again.")


def home(request):
    short_url = None
    short_code = None
    error = None
    long_url_value = ""
    alias_value = ""

    if request.method == "POST":
        long_url_value = request.POST.get("long_url", "")
        alias_value = request.POST.get("custom_alias", "")
        try:
            entry, _ = _create_or_get_short_url(long_url_value, alias_value)
            short_code = entry.short_url
            short_url = request.build_absolute_uri(f"/{entry.short_url}/")
            long_url_value = ""
            alias_value = ""
        except ValidationError as exc:
            error = exc.messages[0] if getattr(exc, "messages", None) else str(exc)

    recent_urls = ShortURL.objects.all()[:10]
    total_links = ShortURL.objects.count()
    total_clicks = sum(ShortURL.objects.values_list("clicks", flat=True))

    return render(
        request,
        "home.html",
        {
            "short_url": short_url,
            "short_code": short_code,
            "error": error,
            "long_url_value": long_url_value,
            "alias_value": alias_value,
            "recent_urls": recent_urls,
            "total_links": total_links,
            "total_clicks": total_clicks,
        },
    )


def redirect_url(request, short_url):
    entry = get_object_or_404(ShortURL, short_url=short_url)
    ShortURL.objects.filter(pk=entry.pk).update(clicks=F("clicks") + 1)
    return redirect(entry.original_url)


@require_POST
def api_shorten(request):
    try:
        payload = json.loads(request.body.decode("utf-8")) if request.body else {}
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"error": "Invalid JSON payload."}, status=400)

    raw_url = payload.get("url") or payload.get("long_url") or ""
    raw_alias = payload.get("alias") or payload.get("custom_alias") or ""
    try:
        entry, created = _create_or_get_short_url(raw_url, raw_alias)
    except ValidationError as exc:
        msg = exc.messages[0] if getattr(exc, "messages", None) else str(exc)
        return JsonResponse({"error": msg}, status=400)

    return JsonResponse(
        {
            "short_code": entry.short_url,
            "short_url": request.build_absolute_uri(f"/{entry.short_url}/"),
            "original_url": entry.original_url,
            "clicks": entry.clicks,
            "created": created,
        },
        status=201 if created else 200,
    )


@require_GET
def api_stats(request, short_url):
    entry = get_object_or_404(ShortURL, short_url=short_url)
    return JsonResponse(
        {
            "short_code": entry.short_url,
            "short_url": request.build_absolute_uri(f"/{entry.short_url}/"),
            "original_url": entry.original_url,
            "clicks": entry.clicks,
            "created_at": entry.created_at.isoformat(),
        }
    )
