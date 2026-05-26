from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from cards import views as cards_views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", cards_views.IndexView.as_view(), name="home"),
    path("cards/", include("cards.urls")),
    path("users/", include("users.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
