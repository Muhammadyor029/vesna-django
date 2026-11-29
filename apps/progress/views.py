import re

from django.db import transaction
from django.db.models import F
from rest_framework import generics, status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle, ScopedRateThrottle
from rest_framework.views import APIView

from .models import GameResult, UserProgress
from .serializers import GameResultSerializer, UserProgressSerializer

SESSION_KEY_RE = re.compile(r'^[A-Za-z0-9_-]{8,64}$')


def resolve_session_key(request, *, required):
    payload = request.data if hasattr(request.data, 'get') else {}
    raw = (
        payload.get('session_key')
        or request.query_params.get('session_key')
        or request.headers.get('X-Session-Key')
    )
    if not raw:
        if required:
            raise ValidationError({'session_key': 'Majburiy.'})
        return 'anon'
    raw = str(raw)
    if not SESSION_KEY_RE.fullmatch(raw):
        raise ValidationError({'session_key': '8-64 belgi: harf, raqam, _ yoki -.'})
    return raw


class ProgressMeView(APIView):
    def get(self, request):
        key = resolve_session_key(request, required=False)
        obj = UserProgress.objects.filter(session_key=key).first()
        if obj is None:
            return Response({'session_key': key, 'stars': 0, 'updated_at': None})
        return Response(UserProgressSerializer(obj).data)


class GameResultCreateView(generics.CreateAPIView):
    queryset = GameResult.objects.all()
    serializer_class = GameResultSerializer
    throttle_classes = [AnonRateThrottle, ScopedRateThrottle]
    throttle_scope = 'progress-write'

    def create(self, request, *args, **kwargs):
        key = resolve_session_key(request, required=True)
        payload = request.data if hasattr(request.data, 'get') else {}
        data = payload.copy()
        data['session_key'] = key
        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    @transaction.atomic
    def perform_create(self, serializer):
        key = serializer.validated_data['session_key']
        progress, _ = UserProgress.objects.get_or_create(session_key=key)
        progress.stars = F('stars') + serializer.validated_data['score']
        progress.save(update_fields=['stars', 'updated_at'])
        serializer.save(session_key=key)
