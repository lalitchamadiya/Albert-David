from django.urls import path
from . import views

app_name = "distributors"

urlpatterns = [
    path("", views.distributor_info, name="info"),
    path("portal/", views.distributor_portal, name="portal"),
]

