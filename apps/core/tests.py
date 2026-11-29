from django.test import TestCase
from django.urls import reverse

from apps.core.context_processors import DEFAULT_SITE_URL


class PageRenderTest(TestCase):
    def test_pages_render_new_shell(self):
        for name in ('sphere', 'games', 'alphabet', 'math', 'guide'):
            with self.subTest(page=name):
                response = self.client.get(reverse(name))
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, 'v-hero')
                self.assertContains(response, 'Fredoka')

    def test_site_domain_is_vesnauz(self):
        response = self.client.get(reverse('sphere'))
        self.assertContains(response, DEFAULT_SITE_URL)
        self.assertNotContains(response, 'vesna-org.onrender.com')

    def test_design_stylesheets_are_linked(self):
        response = self.client.get(reverse('sphere'))
        for name in (
            'tokens', 'shell', 'gallery', 'games', 'alphabet',
            'math', 'guide', 'modal', 'pwa', 'responsive',
        ):
            with self.subTest(stylesheet=name):
                self.assertContains(response, f'css/design/{name}.css')
