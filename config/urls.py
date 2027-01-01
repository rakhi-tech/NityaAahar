from django.urls import path, include


urlpatterns = [
    path("admin/", include("adminpanel.urls")),

    # Public NityaAahar landing page
    path("", include("user_portal.urls")),

]
