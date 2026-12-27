from django.urls import path
from . import views

app_name = "customers"

urlpatterns = [
    path("register/", views.register, name="register"),
    path("portal/", views.customer_portal, name="portal"),
]

