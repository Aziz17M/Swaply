from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.conf.urls.static import static
from django.views.static import serve

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('authapi.urls')),
    path('api/users/', include('users.urls')),
    path('api/skills/', include('skills.urls')),
    path('api/swaps/', include('swaps.urls')),
    path('api/chat/', include('chat.urls')),
    path('api/reviews/', include('reviews.urls')),
    path('api/notifications/', include('notifications.urls')),
    # Serve css/js from frontend/
    re_path(r'^(?P<path>css/.+|js/.+)', serve, {'document_root': settings.FRONTEND_DIR}),
    # Serve HTML pages from frontend/
    re_path(r'^(?P<path>[a-z\-]+\.html)', serve, {'document_root': settings.FRONTEND_DIR}),
    # Root → index.html
    path('', serve, {'document_root': settings.FRONTEND_DIR, 'path': 'index.html'}),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
