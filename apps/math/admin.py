from django.contrib import admin

from .models import MathPrompt, MathTopic, MathTopicTranslation, MultiplicationTable


class MathTopicTranslationInline(admin.TabularInline):
    model = MathTopicTranslation
    extra = 0
    fields = ('lang', 'title', 'sub', 'desc')


class MathPromptInline(admin.TabularInline):
    model = MathPrompt
    extra = 0
    fields = ('lang', 'question', 'options', 'answer', 'explain')


@admin.register(MathTopic)
class MathTopicAdmin(admin.ModelAdmin):
    inlines = (MathTopicTranslationInline, MathPromptInline)
    list_display = ('slug', 'order', 'accent', 'art')
    search_fields = ('slug', 'translations__title')
    list_filter = ('accent', 'art')
    ordering = ('order',)


@admin.register(MathTopicTranslation)
class MathTopicTranslationAdmin(admin.ModelAdmin):
    list_display = ('topic', 'lang', 'title', 'sub')
    search_fields = ('topic__slug', 'title', 'sub')
    list_filter = ('lang',)
    ordering = ('topic__order', 'lang')


@admin.register(MathPrompt)
class MathPromptAdmin(admin.ModelAdmin):
    list_display = ('topic', 'lang', 'question', 'answer')
    search_fields = ('topic__slug', 'question', 'answer')
    list_filter = ('lang',)
    ordering = ('topic__order', 'lang', 'id')


@admin.register(MultiplicationTable)
class MultiplicationTableAdmin(admin.ModelAdmin):
    list_display = ('n', 'rows')
    ordering = ('n',)
