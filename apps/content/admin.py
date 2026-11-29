from django.contrib import admin

from .models import Letter


@admin.register(Letter)
class LetterAdmin(admin.ModelAdmin):
    list_display = ('num', 'upper', 'lower', 'example', 'kind', 'art', 'old')
    search_fields = ('upper', 'lower', 'example', 'hint')
    list_filter = ('kind', 'art')
    ordering = ('num',)
