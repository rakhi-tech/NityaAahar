from django.urls import path, include


urlpatterns = [

    # Public NityaAahar landing page
    path("", include("user_portal.urls")),

]