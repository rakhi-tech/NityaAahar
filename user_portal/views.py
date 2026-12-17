from django.shortcuts import render


def home(request):
    """
    Display the public NityaAahar landing page.
    """
    return render(request, "user/home.html")