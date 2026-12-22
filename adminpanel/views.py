
from django.shortcuts import render, redirect

from rest_framework.decorators import api_view
from rest_framework.response import Response

from pymongo.errors import PyMongoError

from adminpanel.auth_utils import (
    authenticate_admin,
    start_admin_session,
    get_current_admin,
    admin_required,
)


def admin_login(request):
    # If an admin is already logged in, open the dashboard.
    if request.method == "GET":
        if get_current_admin(request):
            return redirect("dashboard")

        return render(request, "admin/login.html")

    if request.method == "POST":
        email = request.POST.get("email", "")
        password = request.POST.get("password", "")

        try:
            admin_data = authenticate_admin(email, password)

            if admin_data:
                start_admin_session(request, admin_data)
                return redirect("dashboard")

            return render(
                request,
                "admin/login.html",
                {"error": "Invalid email or password."}
            )

        except PyMongoError:
            return render(
                request,
                "admin/login.html",
                {
                    "error": (
                        "Unable to connect to the account service. "
                        "Please try again later."
                    )
                },
                status=503
            )

    return redirect("admin_login")


@admin_required
def dashboard(request):
    return render(
        request,
        "admin/dashboard.html",
        {"admin_user": request.admin_user}
    )


@admin_required
def users_page(request):
    return render(
        request,
        "admin/users.html",
        {"admin_user": request.admin_user}
    )


@api_view(["GET"])
def test_api(request):
    return Response({
        "message": "API Working Successfully"
    })
