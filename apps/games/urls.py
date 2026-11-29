from rest_framework.routers import DefaultRouter

from .views import GameCategoryViewSet, GameViewSet

router = DefaultRouter()
router.register('categories', GameCategoryViewSet, basename='game-categories')
router.register('', GameViewSet, basename='games')
urlpatterns = router.urls
