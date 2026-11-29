from apps.core.api import CachedReadOnlyModelViewSet
from apps.core.cache_keys import LETTERS_LIST
from .models import Letter
from .serializers import LetterSerializer


class LetterViewSet(CachedReadOnlyModelViewSet):
    queryset = Letter.objects.all()
    serializer_class = LetterSerializer
    lookup_field = 'num'
    cache_key = LETTERS_LIST
