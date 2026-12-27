from django.urls import path
from . import views

app_name = "administration"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    # Enquiries
    path("enquiries/", views.enquiries_list, name="enquiries"),
    path("enquiries/<int:pk>/", views.enquiry_detail, name="enquiry_detail"),
    path("enquiries/<int:pk>/status/", views.update_enquiry_status, name="update_enquiry_status"),
    # Products
    path("products/", views.products_list, name="products"),
    path("products/add/", views.product_create, name="product_add"),
    path("products/<int:pk>/edit/", views.product_edit, name="product_edit"),
    path("products/<int:pk>/delete/", views.product_delete, name="product_delete"),
    # Services
    path("services/", views.services_list, name="services"),
    path("services/add/", views.service_create, name="service_add"),
    path("services/<int:pk>/edit/", views.service_edit, name="service_edit"),
    path("services/<int:pk>/delete/", views.service_delete, name="service_delete"),
    # Activities
    path("activities/", views.activities_list, name="activities"),
    path("activities/add/", views.activity_create, name="activity_add"),
    path("activities/<int:pk>/edit/", views.activity_edit, name="activity_edit"),
    path("activities/<int:pk>/delete/", views.activity_delete, name="activity_delete"),
    # Distributors
    path("distributors/", views.distributors_list, name="distributors"),
    path("distributors/add/", views.distributor_create, name="distributor_add"),
    path("distributors/<int:pk>/edit/", views.distributor_edit, name="distributor_edit"),
    path("distributors/<int:pk>/status/", views.distributor_status, name="distributor_status"),
    path("distributors/<int:pk>/delete/", views.distributor_delete, name="distributor_delete"),
    # Customers
    path("customers/", views.customers_list, name="customers"),
    path("customers/<int:pk>/", views.customer_detail, name="customer_detail"),
]
