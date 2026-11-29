from django.apps import AppConfig
from django.core.cache import cache
from django.db.models.signals import post_delete, post_save


def invalidate_cache(sender, **kwargs):
    cache.clear()


class GamesConfig(AppConfig):
    default_auto_field='django.db.models.BigAutoField'
    name='apps.games'

    def ready(self):
        from .models import Game, GameCategory, GameQuestion
        for model in (Game, GameCategory, GameQuestion):
            post_save.connect(invalidate_cache, sender=model, dispatch_uid=f'games_{model.__name__}_cache')
            post_delete.connect(invalidate_cache, sender=model, dispatch_uid=f'games_{model.__name__}_cache')
