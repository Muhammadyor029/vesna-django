from django.core.cache import cache
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.api import CachedReadOnlyModelViewSet
from apps.core.cache_keys import MATH_TOPICS_LIST, MULTIPLICATION_ALL
from .models import MathTopic, MultiplicationTable
from .serializers import MathTopicSerializer, MultiplicationTableSerializer


class MathTopicViewSet(CachedReadOnlyModelViewSet):
    queryset = MathTopic.objects.prefetch_related('translations', 'prompts').all()
    serializer_class = MathTopicSerializer
    lookup_field = 'slug'
    cache_key = MATH_TOPICS_LIST


class MultiplicationView(APIView):
    def get(self, request):
        raw = request.query_params.get('n')
        if raw is None:
            data = cache.get(MULTIPLICATION_ALL)
            if data is None:
                queryset = MultiplicationTable.objects.all().order_by('n')
                data = MultiplicationTableSerializer(queryset, many=True).data
                cache.set(MULTIPLICATION_ALL, data, 300)
            return Response(data)

        if not raw.isdigit() or not 1 <= int(raw) <= 9:
            return Response({'detail': 'n 1 dan 9 gacha boʼlishi kerak'}, status=400)

        n = int(raw)
        key = f'{MULTIPLICATION_ALL}:{n}'
        data = cache.get(key)
        if data is None:
            queryset = MultiplicationTable.objects.filter(n=n)
            data = MultiplicationTableSerializer(queryset, many=True).data
            cache.set(key, data, 300)
        return Response(data)
