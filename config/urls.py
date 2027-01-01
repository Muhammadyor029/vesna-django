from pathlib import Path
import mimetypes

from django.conf import settings
from django.contrib import admin
from django.http import FileResponse, Http404
from django.urls import include, path


def serve_static_file(request, relative_path, content_type=None, service_worker=False):
    base = (settings.BASE_DIR / 'static').resolve()
    file_path = (base / Path(relative_path)).resolve()
    if not file_path.is_relative_to(base) or not file_path.is_file():
        raise Http404
    response = FileResponse(
        file_path.open('rb'),
        content_type=content_type or mimetypes.guess_type(file_path)[0],
    )
    if service_worker:
        response['Service-Worker-Allowed'] = '/'
        response['Cache-Control'] = 'no-cache'
    return response


def service_worker(request):
    return serve_static_file(request, 'sw.js', 'application/javascript', True)


def web_manifest(request):
    return serve_static_file(request, 'manifest.webmanifest', 'application/manifest+json')


def asset(request, path):
    return serve_static_file(request, Path('assets') / path)


urlpatterns = [
    path('admin/', admin.site.urls),
    path('hisob/', include('apps.accounts.urls')),
    path('api/v1/', include('api.v1.urls')),
    path('sw.js', service_worker),
    path('manifest.webmanifest', web_manifest),
    path('assets/<path:path>', asset),
    path('', include('apps.core.urls')),
]
