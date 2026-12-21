import json

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from .models import ShortURL
from .utils import generate_short_code, normalize_and_validate_url, validate_custom_alias


class ShortenerUtilsTest(TestCase):
    def test_generate_short_code_length_and_charset(self):
        code = generate_short_code(8)
        self.assertEqual(len(code), 8)
        self.assertTrue(code.isalnum())

    def test_normalize_and_validate_url(self):
        self.assertEqual(normalize_and_validate_url("example.com"), "https://example.com")
        self.assertEqual(normalize_and_validate_url("http://example.com/a"), "http://example.com/a")
        with self.assertRaises(ValidationError):
            normalize_and_validate_url("")
        with self.assertRaises(ValidationError):
            normalize_and_validate_url("javascript:alert(1)")
        with self.assertRaises(ValidationError):
            normalize_and_validate_url("ftp://example.com/file")

    def test_validate_custom_alias(self):
        self.assertEqual(validate_custom_alias(""), "")
        self.assertEqual(validate_custom_alias("my-link_1"), "my-link_1")
        with self.assertRaises(ValidationError):
            validate_custom_alias("admin")
        with self.assertRaises(ValidationError):
            validate_custom_alias("ab")
        with self.assertRaises(ValidationError):
            validate_custom_alias("bad alias!")


class ShortenerViewsAndAPITest(TestCase):
    def test_home_get_and_shorten_dedup(self):
        resp = self.client.get(reverse("home"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "URL Shortener")

        post1 = self.client.post(reverse("home"), {"long_url": "https://example.com/docs"})
        self.assertEqual(post1.status_code, 200)
        self.assertEqual(ShortURL.objects.count(), 1)
        entry = ShortURL.objects.first()
        self.assertEqual(len(entry.short_url), 6)
        self.assertContains(post1, entry.short_url)

        # Duplicate URL returns the existing short code
        post2 = self.client.post(reverse("home"), {"long_url": "https://example.com/docs"})
        self.assertEqual(ShortURL.objects.count(), 1)
        self.assertContains(post2, entry.short_url)

    def test_custom_alias_and_conflict(self):
        resp = self.client.post(
            reverse("home"),
            {"long_url": "https://example.com/custom", "custom_alias": "my-docs"},
        )
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "/my-docs/")

        conflict = self.client.post(
            reverse("home"),
            {"long_url": "https://example.com/other", "custom_alias": "my-docs"},
        )
        self.assertEqual(conflict.status_code, 200)
        self.assertContains(conflict, "already in use")

    def test_invalid_url_shows_error(self):
        resp = self.client.post(reverse("home"), {"long_url": "javascript:alert(1)"})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Only http:// and https:// URLs are supported.")
        self.assertEqual(ShortURL.objects.count(), 0)

    def test_redirect_increments_clicks(self):
        entry = ShortURL.objects.create(original_url="https://example.com/target", short_url="abc123")
        resp = self.client.get(reverse("redirect_url", args=[entry.short_url]))
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(resp["Location"], "https://example.com/target")
        entry.refresh_from_db()
        self.assertEqual(entry.clicks, 1)

        # Unknown short code returns 404
        missing = self.client.get(reverse("redirect_url", args=["nope99"]))
        self.assertEqual(missing.status_code, 404)

    def test_json_api_shorten_and_stats(self):
        bad_json = self.client.post(
            reverse("api_shorten"),
            data="{invalid",
            content_type="application/json",
        )
        self.assertEqual(bad_json.status_code, 400)

        create_resp = self.client.post(
            reverse("api_shorten"),
            data=json.dumps({"url": "https://example.com/api-test", "alias": "api-link"}),
            content_type="application/json",
        )
        self.assertEqual(create_resp.status_code, 201)
        body = create_resp.json()
        self.assertEqual(body["short_code"], "api-link")
        self.assertTrue(body["created"])

        stats_resp = self.client.get(reverse("api_stats", args=["api-link"]))
        self.assertEqual(stats_resp.status_code, 200)
        self.assertEqual(stats_resp.json()["original_url"], "https://example.com/api-test")
        self.assertEqual(stats_resp.json()["clicks"], 0)
