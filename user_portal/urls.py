from django.urls import path

from . import views


app_name = "user_portal"


urlpatterns = [
    path("", views.home, name="home"),
]