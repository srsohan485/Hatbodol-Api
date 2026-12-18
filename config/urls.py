
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    path('admin/', admin.site.urls),
    path("api/auth/", include("authentication.urls")),
    path("api/profile/", include("profiles.urls")),
    path("api/products/", include("products.urls")),
    path("api/chat/", include("chat.urls")),
    path("api/locations/", include("locations.urls")),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
