from django.urls import path

from . import views

app_name = "offers"
urlpatterns = [
    path("company/profile/", views.company_profile, name="company_profile"),
    path("company/", views.CompanyDashboardView.as_view(), name="company_dashboard"),
    path("company/new/", views.OfferCreateView.as_view(), name="offer_create"),
    path("company/<int:pk>/edit/", views.OfferUpdateView.as_view(), name="offer_update"),
    path("company/<int:pk>/delete/", views.OfferDeleteView.as_view(), name="offer_delete"),
    path("", views.OfferListView.as_view(), name="offer_list"),
    path("<int:pk>/<slug:slug>/", views.OfferDetailView.as_view(), name="offer_detail"),
]
