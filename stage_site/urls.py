from django.contrib import admin
from django.urls import include, path
from django.views.generic import TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('offers/', include('offers.urls')),
    path('applications/', include('applications.urls')),
    # temporaire : sera remplacé à l'étape 1A
    path('', TemplateView.as_view(template_name='base.html')),
]