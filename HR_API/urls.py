
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
urlpatterns = [
    path('admin/', admin.site.urls),
    path('account/', include('account.urls')),
    path('franchise/', include('franchise.urls')),
    path('resume/', include('resume.urls')),
    path('work/', include('work.urls')),
    path('placement/', include('placement.urls')),


]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)