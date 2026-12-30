import json
from unittest import mock

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings

from . import mail
from .models import Course, DemoSlot, Lead, Location, Session

HOST = 'www.robolab.ro'
DEMO = {'child_first_name': 'Mara', 'child_age': 8, 'parent_first_name': 'Ion', 'parent_last_name': 'Pop',
        'email': 'ion@example.com', 'phone': '+40 712 345 678'}


@override_settings(ROBOLAB_RESEND_API_KEY='')
class RobolabTests(TestCase):
    def get(self, path, host=HOST):
        return self.client.get(path, headers={'host': host})

    def post(self, path, data):
        return self.client.post(path, data, headers={'host': HOST})

    def test_host_picks_the_site(self):
        self.assertTemplateUsed(self.get('/'), 'robolab/home.html')
        self.assertTemplateUsed(self.get('/', 'localhost'), 'courses/home.html')
        self.assertEqual(self.get('/admin/').status_code, 404)
        self.assertEqual(self.get('/pret', 'localhost').status_code, 404)

    def test_every_page_and_sitemap_url_renders(self):
        import re
        paths = re.findall(r'<loc>https://www\.robolab\.ro(.*?)</loc>', self.get('/sitemap.xml').content.decode())
        self.assertIn('/cursuri/primii-pasi-programare', paths)
        self.assertIn('/cursuri/game-dev', paths)
        for path in [*paths, '/multumim/', '/cursuri/primii-pasi-programare/inscriere', '/cursuri/?age_in=7-10']:
            with self.subTest(path):
                self.assertEqual(self.get(path).status_code, 200)

    def test_old_addresses_redirect(self):
        for old, new in {
            '/cursuri/curs-primii-pasi-in-programare-copii': '/cursuri/primii-pasi-programare',
            '/cursuri/curs-programare-roblox-game-maker': '/cursuri/',
            '/cursuri/minecraft-modding-java/application-form': '/cursuri/minecraft-modding-java/inscriere',
            '/contacts/contact': '/contact/',
        }.items():
            with self.subTest(old):
                self.assertEqual(self.get(old).headers['Location'], new)

    def test_preview_is_not_indexed_or_tracked(self):
        preview = self.get('/', 'nou.robolab.ro')
        self.assertIn('noindex', preview.headers['X-Robots-Tag'])
        self.assertNotContains(preview, 'GTM-')
        live = self.get('/')
        self.assertNotIn('X-Robots-Tag', live.headers)
        self.assertContains(live, 'GTM-')

    def test_inactive_course_and_empty_category_disappear(self):
        Course.objects.filter(slug='minecraft-modding-java').update(is_active=False)
        self.assertEqual(self.get('/cursuri/minecraft-modding-java').status_code, 404)
        self.assertNotContains(self.get('/'), 'Game Dev')

    def test_course_page_is_short(self):
        page = self.get('/cursuri/primii-pasi-programare').content.decode()
        short, full = page.split('<details class="full">')
        self.assertIn('<h1>Primii pași în programare</h1>', short)
        self.assertIn('Creează jocuri simple', short)
        self.assertNotIn('Obiectivul principal', short)
        self.assertIn('Obiectivul principal', full)

    def test_every_picture_and_icon_has_a_file(self):
        from django.contrib.staticfiles import finders

        from .models import Icon, Picture
        for name in [*Picture.values, *(f'i-{i}' for i in Icon.values), 'familie', 'harta']:
            with self.subTest(name):
                self.assertTrue(finders.find(f'robolab/ill/{name}.svg'))

    def test_age_filter(self):
        response = self.get('/cursuri/?age_in=12-14')
        self.assertEqual([c.slug for c in response.context['courses']], ['minecraft-modding-java'])

    def test_demo_is_saved_even_when_mail_fails(self):
        course = Course.objects.get(slug='primii-pasi-programare')
        slot = DemoSlot.objects.first()
        response = self.post('/lectie-demo/', {**DEMO, 'course': course.pk, 'location': slot.location_id,
                                               'slot': slot.pk})
        self.assertRedirects(response, '/multumim/', fetch_redirect_response=False)
        lead = Lead.objects.get()
        self.assertEqual((lead.kind, lead.course, lead.phone, lead.schedule),
                         ('demo', course, '0712345678', str(slot)))
        self.assertEqual(lead.notify_status, 'failed')
        self.assertContains(self.get('/multumim/'), 'data-lead="demo"')
        self.assertNotContains(self.get('/multumim/'), 'data-lead')

        with mock.patch.object(mail, 'send') as send:
            self.assertTrue(mail.deliver(lead))
            self.assertEqual(send.call_count, 2)
            mail.deliver(lead)
            self.assertEqual(send.call_count, 2)
        self.assertEqual((lead.notify_status, lead.confirm_status, lead.mail_error), ('sent', 'sent', ''))

    @override_settings(ROBOLAB_RESEND_API_KEY='cheie', ROBOLAB_FROM_EMAIL='robo@robolab.ro')
    def test_resend_request(self):
        with mock.patch('robolab.mail.urllib.request.urlopen') as urlopen:
            mail.send('ion@example.com', 'Subiect', 'Text', 'robo@robolab.ro')
        request = urlopen.call_args.args[0]
        self.assertEqual(request.full_url, 'https://api.resend.com/emails')
        self.assertEqual(request.get_header('Authorization'), 'Bearer cheie')
        self.assertNotIn('Python-urllib', request.get_header('User-agent'))
        self.assertEqual(json.loads(request.data), {
            'from': 'Robolab <robo@robolab.ro>', 'to': ['ion@example.com'],
            'subject': 'Subiect', 'text': 'Text', 'reply_to': 'robo@robolab.ro'})

    def test_demo_validation(self):
        slot = DemoSlot.objects.first()
        other = Location.objects.exclude(pk=slot.location_id).first()
        response = self.post('/lectie-demo/', {**DEMO, 'phone': '0712', 'location': other.pk, 'slot': slot.pk})
        self.assertEqual(response.status_code, 422)
        self.assertEqual(set(response.context['form'].errors), {'phone', 'slot'})

    def test_contact_message_is_listed_in_admin(self):
        self.post('/contact/', {**{k: v for k, v in DEMO.items() if k.startswith('parent') or k in ('email', 'phone')},
                                'message': 'Aveți locuri?'})
        self.assertEqual((Lead.objects.get().kind, Lead.objects.get().message), ('contact', 'Aveți locuri?'))
        self.client.force_login(get_user_model().objects.create_superuser('sef', 'sef@example.com', 'x'))
        self.assertContains(self.get('/admin/robolab/lead/', 'localhost'), 'Mesaj de contact</td>')

    def test_forms_link_to_privacy_policy(self):
        for path in ('/lectie-demo/', '/contact/', '/cursuri/primii-pasi-programare/inscriere'):
            self.assertContains(self.get(path), 'href="/confidentialitate/"', count=3)

    def test_honeypot(self):
        self.post('/contact/', {**DEMO, 'message': 'x', 'website': 'spam'})
        self.assertFalse(Lead.objects.exists())

    def test_enrollment(self):
        course = Course.objects.get(slug='primii-pasi-programare')
        edition = course.editions.get()
        Session.objects.create(edition=edition, weekday=1, start_time='18:00')
        Session.objects.create(edition=edition, weekday=3, start_time='18:00')
        data = {**DEMO, 'location': edition.locations.first().pk, 'address': 'Str. X 1', 'city': 'București',
                'county': 'București'}
        path = '/cursuri/primii-pasi-programare/inscriere'
        self.assertIn('schedule', self.post(path, data).context['form'].errors)
        self.assertEqual(self.post(path, {**data, 'schedule': 'Luni 18:00 și Miercuri 18:00'}).status_code, 302)
        lead = Lead.objects.get()
        self.assertEqual((lead.kind, lead.course, lead.schedule),
                         ('inscriere', course, 'Luni 18:00 și Miercuri 18:00'))
