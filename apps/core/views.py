from django.http import HttpResponse
from django.shortcuts import render
from django.urls import reverse

from apps.cohorts.models import Track
from apps.reviews.models import Review

from .models import FAQ


def home(request):
    tracks = Track.objects.filter(is_active=True)
    reviews = Review.objects.filter(status=Review.Status.APPROVED).select_related("reviewer")[:6]
    faqs = FAQ.objects.all()[:5]
    return render(request, "core/home.html", {"tracks": tracks, "reviews": reviews, "faqs": faqs})


def about(request):
    return render(request, "core/about.html")


def faq(request):
    faqs = FAQ.objects.all()
    return render(request, "core/faq.html", {"faqs": faqs})


def contact(request):
    return render(request, "core/contact.html")


def privacy_policy(request):
    return render(request, "core/privacy.html")


def terms_of_service(request):
    return render(request, "core/terms.html")


def cookie_policy(request):
    return render(request, "core/cookies.html")


def error_404(request, exception=None):
    return render(request, "404.html", status=404)


def error_500(request):
    return render(request, "500.html", status=500)


def robots_txt(request):
    origin = f"{request.scheme}://{request.get_host()}"
    lines = [
        "# AI answer engines and search crawlers are welcome on public pages.",
        "User-agent: *",
        "Allow: /",
        "Disallow: /admin/",
        "Disallow: /accounts/",
        "Disallow: /dashboard/",
        "Disallow: /pay/",
        "",
    ]
    for bot in ("GPTBot", "OAI-SearchBot", "ChatGPT-User", "PerplexityBot", "ClaudeBot",
                "Claude-SearchBot", "Google-Extended", "Applebot-Extended", "CCBot"):
        lines += [f"User-agent: {bot}", "Allow: /", "Disallow: /admin/", "Disallow: /accounts/",
                  "Disallow: /dashboard/", "Disallow: /pay/", ""]
    lines += [f"Sitemap: {origin}/sitemap.xml", f"# LLM summary: {origin}/llms.txt"]
    return HttpResponse("\n".join(lines) + "\n", content_type="text/plain; charset=utf-8")


def llms_txt(request):
    origin = f"{request.scheme}://{request.get_host()}"
    out = [
        "# Code Secure Academy",
        "",
        "> Practical, cohort-based tech training in Frontend Development, Backend Development, "
        "Cybersecurity and Graphic Design, built for Nigeria. Students enroll in a track, join a "
        "cohort and learn by building.",
        "",
        "## Tracks and upcoming cohorts",
    ]
    for track in Track.objects.filter(is_active=True):
        line = f"- [{track.name}]({origin}{track.get_absolute_url()})"
        if track.tagline:
            line += f": {track.tagline}"
        out.append(line)
        cohort = track.next_cohort
        if cohort:
            out.append(
                f"  - Next cohort: starts {cohort.start_date:%B} {cohort.start_date.day}, {cohort.start_date.year}, ends {cohort.end_date:%B} {cohort.end_date.day}, {cohort.end_date.year}; "
                f"price NGN {cohort.price_naira:,.0f}; "
                f"{'enrollment open' if cohort.accepting_enrollment else 'currently full or closed'}."
            )
    out += ["", "## Frequently asked questions"]
    for f in FAQ.objects.all():
        out.append(f"- Q: {f.question}")
        out.append(f"  A: {' '.join(f.answer.split())}")
    out += [
        "",
        "## Key pages",
        f"- [Home]({origin}/)",
        f"- [About]({origin}{reverse('about')})",
        f"- [FAQ]({origin}{reverse('faq')})",
        f"- [Contact]({origin}{reverse('contact')})",
        "",
    ]
    return HttpResponse("\n".join(out), content_type="text/plain; charset=utf-8")
