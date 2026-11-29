from django.contrib import admin

from .models import GameResult, UserProgress


@admin.register(UserProgress)
class UserProgressAdmin(admin.ModelAdmin):
    list_display = ('session_key', 'stars', 'updated_at')
    search_fields = ('session_key',)
    readonly_fields = ('updated_at',)
    ordering = ('-updated_at',)


@admin.register(GameResult)
class GameResultAdmin(admin.ModelAdmin):
    list_display = ('session_key', 'game_external_id', 'score', 'created_at')
    search_fields = ('session_key',)
    list_filter = ('game_external_id',)
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)
