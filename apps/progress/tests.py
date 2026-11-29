from django.core.cache import cache
from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from apps.progress.models import GameResult, UserProgress


class ProgressApiTest(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()

    def test_result_updates_progress(self):
        response = self.client.post(
            '/api/v1/progress/results/',
            {'session_key': 'test-session', 'game_external_id': 1, 'score': 12},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(GameResult.objects.count(), 1)
        self.assertEqual(UserProgress.objects.get(session_key='test-session').stars, 12)

    def test_progress_endpoint_uses_header_without_writing(self):
        response = self.client.get('/api/v1/progress/me/', HTTP_X_SESSION_KEY='header-session')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()['session_key'], 'header-session')
        self.assertEqual(response.json()['stars'], 0)
        self.assertEqual(UserProgress.objects.count(), 0)

    def test_result_endpoint_accepts_header_session(self):
        response = self.client.post(
            '/api/v1/progress/results/',
            {'game_external_id': 2, 'score': 7},
            format='json',
            HTTP_X_SESSION_KEY='header-result',
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(UserProgress.objects.get(session_key='header-result').stars, 7)

    def test_long_session_key_is_rejected(self):
        response = self.client.get(f'/api/v1/progress/me/?session_key={"x" * 80}')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(UserProgress.objects.count(), 0)

    def test_result_requires_session_key(self):
        response = self.client.post(
            '/api/v1/progress/results/',
            {'game_external_id': 1, 'score': 5},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(GameResult.objects.count(), 0)

    def test_invalid_session_key_is_rejected(self):
        response = self.client.post(
            '/api/v1/progress/results/',
            {'session_key': 'bad key', 'game_external_id': 1, 'score': 5},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(GameResult.objects.count(), 0)

    def test_score_accumulates(self):
        for score in (3, 4):
            response = self.client.post(
                '/api/v1/progress/results/',
                {'session_key': 'score-session', 'game_external_id': 1, 'score': score},
                format='json',
            )
            self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(UserProgress.objects.get(session_key='score-session').stars, 7)
