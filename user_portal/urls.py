from django.urls import path

from . import views


app_name = "user_portal"


urlpatterns = [

    # Public landing page
    path("", views.home, name="home"),

    # Customer registration
    path(
        "user/register/",
        views.register_page,
        name="register",
    ),

    # Customer login
    path(
        "user/login/",
        views.login_page,
        name="login",
    ),

    # Customer dashboard
    path(
        "user/dashboard/",
        views.dashboard_page,
        name="dashboard",
    ),

    # Customer profile
    path(
        "user/profile/",
        views.profile_page,
        name="profile",
    ),

]