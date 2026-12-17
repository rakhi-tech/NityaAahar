from django.urls import path
from .views import dashboard, test_api, users_page

urlpatterns = [
    path('', dashboard, name='dashboard'),
    path('users/', users_page, name='users'),
    path('test/', test_api, name='test_api'),
]