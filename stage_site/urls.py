from django.contrib import admin
from django.urls import include, path

from offers.views import OfferListView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('offers/', include('offers.urls')),
    path('applications/', include('applications.urls')),
    path('', OfferListView.as_view(), name='home'),
]
