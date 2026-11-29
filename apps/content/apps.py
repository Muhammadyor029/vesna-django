from django.apps import AppConfig
from django.core.cache import cache
from django.db.models.signals import post_delete, post_save


def invalidate_cache(sender, **kwargs):
    cache.clear()


class ContentConfig(AppConfig):
    default_auto_field='django.db.models.BigAutoField'
    name='apps.content'

    def ready(self):
        from .models import Letter
        post_save.connect(invalidate_cache, sender=Letter, dispatch_uid='content_letter_cache')
        post_delete.connect(invalidate_cache, sender=Letter, dispatch_uid='content_letter_cache')
