from django.contrib import admin
from django.urls import include, path

from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('offers/', include('offers.urls')),
    path('applications/', include('applications.urls')),
    path('', RedirectView.as_view(
    pattern_name='offers:offer_list',
    permanent=False,
    query_string=True
), name='home'),
]
