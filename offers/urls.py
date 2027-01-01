from django.urls import path

from . import views

app_name = "offers"
urlpatterns = [
    path("company/profile/", views.CompanyProfileView.as_view(), name="company_profile"),
    path("company/", views.CompanyDashboardView.as_view(), name="company_dashboard"),
    path("create/", views.OfferCreateView.as_view(), name="offer_create"),
    path("<int:pk>/edit/", views.OfferUpdateView.as_view(), name="offer_update"),
    path("<int:pk>/delete/", views.OfferDeleteView.as_view(), name="offer_delete"),
    path("", views.OfferListView.as_view(), name="offer_list"),
    path("<int:pk>/<slug:slug>/", views.OfferDetailView.as_view(), name="offer_detail"),
]
