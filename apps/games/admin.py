from django.contrib import admin

from .models import Game, GameCategory, GameQuestion


class GameQuestionInline(admin.TabularInline):
    model = GameQuestion
    extra = 0
    fields = ('lang', 'payload')


@admin.register(GameCategory)
class GameCategoryAdmin(admin.ModelAdmin):
    list_display = ('slug', 'title')
    search_fields = ('slug', 'title')
    prepopulated_fields = {'slug': ('title',)}
    ordering = ('slug',)


@admin.register(Game)
class GameAdmin(admin.ModelAdmin):
    inlines = (GameQuestionInline,)
    list_display = ('external_id', 'title', 'category', 'game_type', 'art', 'accent')
    search_fields = ('title', 'description', 'game_type')
    list_filter = ('category', 'game_type', 'art')
    ordering = ('external_id',)


@admin.register(GameQuestion)
class GameQuestionAdmin(admin.ModelAdmin):
    list_display = ('game', 'lang')
    search_fields = ('game__title', 'lang')
    list_filter = ('lang',)
