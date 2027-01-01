from django.urls import path
from . import views

app_name = 'applications'
urlpatterns = [
    path('apply/<int:offer_id>/', views.apply, name='apply'),
    path('mine/', views.MyApplicationsView.as_view(), name='my_applications'),
    path('<int:pk>/cv/', views.download_cv, name='download_cv'),
    path('offer/<int:offer_id>/', views.OfferApplicationsView.as_view(), name='offer_applications'),
 path('<int:pk>/status/', views.update_status, name='update_status'),

]