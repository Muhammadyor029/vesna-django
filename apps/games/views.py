from apps.core.api import CachedReadOnlyModelViewSet
from apps.core.cache_keys import GAME_CATEGORIES_LIST, GAMES_LIST
from .models import Game, GameCategory
from .serializers import GameCategorySerializer, GameSerializer


class GameCategoryViewSet(CachedReadOnlyModelViewSet):
    queryset = GameCategory.objects.all()
    serializer_class = GameCategorySerializer
    lookup_field = 'slug'
    cache_key = GAME_CATEGORIES_LIST


class GameViewSet(CachedReadOnlyModelViewSet):
    queryset = Game.objects.select_related('category').prefetch_related('questions').all()
    serializer_class = GameSerializer
    lookup_field = 'external_id'
    cache_key = GAMES_LIST
