from django.core.management import call_command
from django.test import TestCase
from rest_framework.test import APIClient

from apps.content.models import Letter


class ContentSeedTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_initial_data', verbosity=0)

    def test_letters_are_seeded(self):
        self.assertEqual(Letter.objects.count(), 29)
        self.assertEqual(Letter.objects.get(num=21).upper, 'Ş')
        self.assertEqual(Letter.objects.get(num=29).lower, 'ʼ')

    def test_letters_endpoint(self):
        response = APIClient().get('/api/v1/content/letters/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 29)
