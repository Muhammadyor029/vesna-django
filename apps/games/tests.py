from django.core.management import call_command
from django.test import TestCase
from rest_framework.test import APIClient

from apps.games.models import Game, GameCategory


class GamesSeedTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_initial_data', verbosity=0)

    def test_games_are_seeded(self):
        self.assertEqual(GameCategory.objects.count(), 11)
        self.assertEqual(Game.objects.count(), 41)
        self.assertEqual(Game.objects.get(external_id=41).title, 'Gildirak Tanlovi')
        self.assertEqual(Game.objects.get(external_id=1).config['glyph'], 'Ş ş')

    def test_game_endpoints(self):
        client = APIClient()
        games = client.get('/api/v1/games/')
        categories = client.get('/api/v1/games/categories/')
        detail = client.get('/api/v1/games/1/')
        self.assertEqual(games.status_code, 200)
        self.assertEqual(len(games.json()), 41)
        self.assertEqual(categories.status_code, 200)
        self.assertEqual(len(categories.json()), 11)
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(detail.json()['game_type'], 'picture-hunt')
