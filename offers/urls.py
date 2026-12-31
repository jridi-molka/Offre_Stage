from django.urls import path

from .views import OfferDetailView, OfferListView

app_name = "offers"
urlpatterns = [
    path("", OfferListView.as_view(), name="offer_list"),
    path("<int:pk>/<slug:slug>/", OfferDetailView.as_view(), name="offer_detail"),
]
