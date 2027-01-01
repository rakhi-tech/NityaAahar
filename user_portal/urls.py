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
    path("login/", views.login_page, name="common_login"),
    path(
        "user/login/",
        views.login_page,
        name="login",
    ),
    path(
    "user/logout/",
    views.logout_page,
    name="logout",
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

    # Customer edit profile
    path(
        "user/edit-profile/",
        views.edit_profile_page,
        name="edit_profile",
    ),
    # Customer assigned meal plan
    path(
        "user/meal-plan/",
        views.meal_plan_page,
        name="meal_plan",
    ),
        # Customer daily meals
    path(
        "user/daily-meals/",
        views.daily_meals_page,
        name="daily_meals",
    ),
        # Customer pause and resume requests
    path(
        "user/pause-resume/",
        views.pause_resume_page,
        name="pause_resume",
    ),
    path(
    "user/pickup-delivery/",
    views.pickup_delivery_page,
    name="pickup_delivery",
),
path(
    "user/tiffin-status/",
    views.tiffin_status_page,
    name="tiffin_status",
),
path(
    "user/bills-payments/",
    views.bills_payments_page,
    name="bills_payments",
),
path(
    "user/credits/",
    views.credits_page,
    name="credits",
),
path(
    "user/notifications/",
    views.notifications_page,
    name="notifications",
),
]
