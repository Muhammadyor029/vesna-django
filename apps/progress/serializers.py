import json

from django.core.validators import RegexValidator
from rest_framework import serializers

from .models import GameResult, UserProgress

SESSION_KEY_VALIDATOR = RegexValidator(
    r'^[A-Za-z0-9_-]{8,64}$',
    '8-64 belgi: harf, raqam, _ yoki -.',
)


class GameResultSerializer(serializers.ModelSerializer):
    session_key = serializers.CharField(
        max_length=64,
        required=False,
        allow_blank=False,
        validators=[SESSION_KEY_VALIDATOR],
    )
    game_external_id = serializers.IntegerField(min_value=1, max_value=32767)
    score = serializers.IntegerField(min_value=0, max_value=1000)

    class Meta:
        model = GameResult
        fields = ['id', 'session_key', 'game_external_id', 'score', 'payload', 'created_at']
        read_only_fields = ['id', 'created_at']

    def validate_payload(self, value):
        if len(json.dumps(value, ensure_ascii=False)) > 4096:
            raise serializers.ValidationError('payload juda katta.')
        return value


class UserProgressSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProgress
        fields = ['session_key', 'stars', 'updated_at']
