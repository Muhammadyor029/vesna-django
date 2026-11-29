from django.core.cache import cache
from rest_framework import viewsets
from rest_framework.response import Response

from apps.core.cache_keys import CACHE_TIMEOUT


class CachedReadOnlyModelViewSet(viewsets.ReadOnlyModelViewSet):
    cache_key = ''
    cache_timeout = CACHE_TIMEOUT

    def list(self, request, *args, **kwargs):
        data = cache.get(self.cache_key)
        if data is None:
            queryset = self.filter_queryset(self.get_queryset())
            data = self.get_serializer(queryset, many=True).data
            cache.set(self.cache_key, data, self.cache_timeout)
        return Response(data)

    def retrieve(self, request, *args, **kwargs):
        key = f'{self.cache_key}:{kwargs[self.lookup_field]}'
        data = cache.get(key)
        if data is None:
            data = self.get_serializer(self.get_object()).data
            cache.set(key, data, self.cache_timeout)
        return Response(data)
