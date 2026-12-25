
from django.urls import path

from .views import (
    dashboard,
    test_api,
    users_page,
    customer_detail,
    admin_login,
    admin_logout,
    plans_page,
    toggle_plan_status,
    pause_requests_page,
    review_pause_request,
    subscriptions_page,
    pickup_delivery_page,
    update_delivery_status,
)

urlpatterns = [
    path("pause-requests/<str:request_id>/review/", review_pause_request, name="review_pause_request"),
    path("pause-requests/", pause_requests_page, name="pause_requests"),
    path("", dashboard, name="dashboard"),
    path("users/", users_page, name="users"),
    path("users/<str:customer_id>/", customer_detail, name="customer_detail"),
    path("plans/", plans_page, name="plans"),
    path("subscriptions/", subscriptions_page, name="subscriptions"),
    path("pickup-delivery/", pickup_delivery_page, name="pickup_delivery"),
    path("pickup-delivery/<str:record_id>/update/", update_delivery_status, name="update_delivery_status"),
    path("plans/<str:plan_id>/toggle/", toggle_plan_status, name="toggle_plan_status"),
    path("test/", test_api, name="test_api"),
    path("admin-login/", admin_login, name="admin_login"),
    path("admin-logout/", admin_logout, name="admin_logout"),
]
