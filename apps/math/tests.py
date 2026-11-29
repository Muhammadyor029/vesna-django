from django.core.management import call_command
from django.test import TestCase
from rest_framework.test import APIClient

from apps.math.models import MathPrompt, MathTopic, MathTopicTranslation, MultiplicationTable


class MathSeedTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_initial_data', verbosity=0)

    def test_math_data_is_seeded(self):
        self.assertEqual(MathTopic.objects.count(), 6)
        self.assertEqual(MathTopicTranslation.objects.count(), 24)
        self.assertEqual(MathPrompt.objects.count(), 72)
        self.assertEqual(MultiplicationTable.objects.count(), 9)
        self.assertEqual(MultiplicationTable.objects.get(n=9).rows[-1]['result'], 90)
        self.assertEqual(MathTopic.objects.get(slug='karra').config['itemIds'], [18, 21, 37])

    def test_math_endpoints(self):
        client = APIClient()
        topics = client.get('/api/v1/math/topics/')
        table = client.get('/api/v1/math/multiplication/?n=2')
        invalid = client.get('/api/v1/math/multiplication/?n=10')
        self.assertEqual(topics.status_code, 200)
        self.assertEqual(len(topics.json()), 6)
        self.assertEqual(table.status_code, 200)
        self.assertEqual(table.json()[0]['rows'][0], {'m': 1, 'result': 2})
        self.assertEqual(invalid.status_code, 400)
