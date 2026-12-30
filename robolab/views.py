from django.conf import settings
from django.db.models import Prefetch
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from . import mail
from .forms import ContactForm, DemoForm, EnrollForm
from .models import AgeGroup, Category, Course, Edition, Location

# Adresele vechi indexate de Google care azi dau 404 (sitemap-ul din 2021).
LEGACY_SLUGS = {
    'curs-primii-pasi-in-programare-copii': 'primii-pasi-programare',
    'curs-programare-minecraft-modding-java': 'minecraft-modding-java',
    'curs-primii-pasi-in-robotica-copii': None,
    'curs-programare-minecraft-world-designer': None,
    'curs-programare-roblox-game-maker': None,
}


def active_courses():
    return Course.objects.filter(is_active=True).select_related('category').prefetch_related(
        'highlights',
        Prefetch('editions', Edition.objects.filter(is_active=True).prefetch_related(
            'ages', 'locations', 'requirements', 'sessions')))


def page(request, template, context=None, status=200):
    base = {
        'categories': Category.objects.filter(courses__is_active=True).distinct(),
        'canonical': f'https://{settings.ROBOLAB_CANONICAL_HOST}{request.path}',
        'tracking': request.robolab_live,
        'gtm_id': settings.ROBOLAB_GTM_ID,
        'pixel_id': settings.ROBOLAB_PIXEL_ID,
        'phone': '0731 499 400',
        'phone_href': '+40731499400',
        'email': 'robo@robolab.ro',
    }
    return render(request, f'robolab/{template}.html', {**base, **(context or {})}, status=status)


def home(request):
    courses = list(active_courses())
    by_age = {}
    for course in courses:
        for age in course.age_groups:
            by_age.setdefault(age.code, course)
    return page(request, 'home', {
        'courses': courses,
        'stages': [(code, by_age.get(code)) for code in ('7-10', '10-12', '12-14')],
    })


def courses(request, category=None):
    items = active_courses()
    if category:
        items = items.filter(category=category)
    items = list(items)
    ages = list(AgeGroup.objects.all())
    selected = next((a for a in ages if a.code == request.GET.get('age_in')), None)
    if selected:
        items = [c for c in items if selected in c.age_groups]
    return page(request, 'courses', {
        'picture': category.picture if category else 'baiat', 'courses': items, 'ages': ages, 'selected': selected, 'category': category})


def course(request, slug):
    """/cursuri/<slug> este fie o categorie, fie un curs."""
    category = Category.objects.filter(slug=slug).first()
    if category:
        return courses(request, category)
    if slug in LEGACY_SLUGS:
        target = LEGACY_SLUGS[slug]
        return redirect('course', target, permanent=True) if target else redirect('courses')
    item = get_object_or_404(active_courses(), slug=slug)
    upcoming = item.next_course if item.next_course and item.next_course.is_active else None
    return page(request, 'course', {'picture': item.picture, 'course': item, 'next_course': upcoming})


def handle_form(request, form, template, context=None):
    if request.method == 'POST' and form.is_valid():
        if not form.is_spam:
            lead = form.save()
            mail.deliver(lead)
            request.session['robolab_lead_kind'] = lead.kind
        return redirect('thanks')
    return page(request, template, {'form': form, **(context or {})},
                status=422 if form.is_bound else 200)


def demo(request):
    initial = {'course': Course.objects.filter(is_active=True, slug=request.GET.get('curs', '')).first()}
    return handle_form(request, DemoForm(request.POST or None, initial=initial), 'demo', {'picture': 'robot'})


def enroll(request, slug):
    if slug in LEGACY_SLUGS:
        target = LEGACY_SLUGS[slug]
        return redirect('enroll', target, permanent=True) if target else redirect('courses')
    item = get_object_or_404(active_courses(), slug=slug)
    return handle_form(request, EnrollForm(request.POST or None, course=item), 'enroll', {'picture': item.picture, 'course': item})


def enroll_legacy(request, slug):
    return redirect('enroll', slug, permanent=True)


def contact(request):
    return handle_form(request, ContactForm(request.POST or None), 'contact', {'picture': 'robot'})


def thanks(request):
    kind = request.session.pop('robolab_lead_kind', '')
    return page(request, 'thanks', {'picture': 'baiat', 'lead_kind': kind})


def price(request):
    return page(request, 'price', {'picture': 'creion'})


def about(request):
    return page(request, 'about', {'picture': 'familie'})


def privacy(request):
    return page(request, 'privacy')


def locations(request):
    return page(request, 'locations', {'picture': 'harta', 'locations': Location.objects.filter(is_active=True)})


def robots(request):
    if not request.robolab_live:
        return HttpResponse('User-agent: *\nDisallow: /\n', content_type='text/plain')
    return HttpResponse(
        'User-agent: *\nDisallow: /multumim/\n'
        f'Sitemap: https://{settings.ROBOLAB_CANONICAL_HOST}/sitemap.xml\n', content_type='text/plain')


def sitemap(request):
    paths = [reverse(n) for n in ('home', 'courses', 'price', 'about', 'locations', 'demo', 'contact', 'privacy')]
    paths += [reverse('course', args=[c.slug]) for c in Category.objects.filter(courses__is_active=True).distinct()]
    paths += [c.get_absolute_url() for c in Course.objects.filter(is_active=True)]
    urls = ''.join(f'<url><loc>https://{settings.ROBOLAB_CANONICAL_HOST}{p}</loc></url>' for p in paths)
    return HttpResponse(
        '<?xml version="1.0" encoding="UTF-8"?>'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>',
        content_type='application/xml')


def not_found(request, exception=None):
    return page(request, '404', {'picture': 'robot'}, status=404)
