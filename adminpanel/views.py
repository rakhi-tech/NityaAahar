from django.shortcuts import render




def dashboard(request):
    return render(request, 'admin/dashboard.html')
def users_page(request):
    return render(request, 'admin/users.html')

from rest_framework.decorators import api_view
from rest_framework.response import Response

@api_view(['GET'])
def test_api(request):
    return Response({
        "message": "API Working Successfully"
    })