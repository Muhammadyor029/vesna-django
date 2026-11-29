from django.apps import AppConfig
from django.core.cache import cache
from django.db.models.signals import post_delete, post_save


def invalidate_cache(sender, **kwargs):
    cache.clear()


class MathConfig(AppConfig):
    default_auto_field='django.db.models.BigAutoField'
    name='apps.math'

    def ready(self):
        from .models import MathPrompt, MathTopic, MathTopicTranslation, MultiplicationTable
        for model in (MathTopic, MathTopicTranslation, MathPrompt, MultiplicationTable):
            post_save.connect(invalidate_cache, sender=model, dispatch_uid=f'math_{model.__name__}_cache')
            post_delete.connect(invalidate_cache, sender=model, dispatch_uid=f'math_{model.__name__}_cache')
