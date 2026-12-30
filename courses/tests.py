from django.test import TestCase


class PrivacyPageTests(TestCase):
    def test_page_and_links(self):
        self.assertContains(self.client.get('/confidentialitate/'), 'Platforma Recreativo SRL')
        for path, links in {'/': 2, '/contact/': 3, '/lectie-demo/': 3, '/termeni-si-conditii/': 3}.items():
            with self.subTest(path):
                self.assertContains(self.client.get(path), 'href="/confidentialitate/"', count=links)
