from django.urls import path
from . import views

app_name = "core"

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("activities/", views.activities_list, name="activities"),
    path("activities/<slug:slug>/", views.activity_detail, name="activity_detail"),
    path("contact/", views.contact, name="contact"),
]

