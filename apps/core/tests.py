from django.test import TestCase, override_settings

from .models import FAQ

# Create your tests here.


@override_settings(STORAGES={
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
})
class AEOTests(TestCase):
    """robots.txt, llms.txt and JSON-LD structured data for answer engines."""

    def setUp(self):
        import datetime

        from apps.cohorts.models import Cohort, Track

        self.track = Track.objects.create(slug="cybersecurity", name="Cybersecurity", tagline="Defend systems")
        Cohort.objects.create(
            track=self.track, start_date=datetime.date(2027, 2, 1),
            end_date=datetime.date(2027, 3, 26), price_naira=50000, seat_count=20,
        )
        FAQ.objects.create(question="How long is a cohort?", answer="8 weeks.")

    def test_robots_and_llms(self):
        r = self.client.get("/robots.txt", secure=True)
        self.assertContains(r, "GPTBot")
        self.assertContains(r, "Sitemap:")
        r = self.client.get("/llms.txt", secure=True)
        self.assertContains(r, "February 1, 2027")
        self.assertContains(r, "How long is a cohort?")

    def test_jsonld(self):
        self.assertContains(self.client.get("/", secure=True), "EducationalOrganization")
        self.assertContains(self.client.get("/faq/", secure=True), "FAQPage")
        r = self.client.get(self.track.get_absolute_url(), secure=True)
        self.assertContains(r, '"startDate": "2027-02-01"')
        self.assertContains(r, 'rel="canonical"')
