from django.urls import path
from userpanel import views

urlpatterns = [
    path("login/", views.customer_login, name="customer_login"),
    path("dashboard/", views.customer_dashboard, name="customer_dashboard"),
    path("logout/", views.customer_logout, name="customer_logout"),
    path("meal-preferences/", views.customer_meal_preferences, name="customer_meal_preferences"),
]
