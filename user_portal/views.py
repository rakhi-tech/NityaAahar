import re

from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.shortcuts import render


def home(request):
    """
    Display the public NityaAahar landing page.
    """
    return render(request, "user/home.html")


def register_page(request):
    """
    Display the registration page and validate submitted details.
    """

    errors = []
    form_data = {}

    if request.method == "POST":

        full_name = request.POST.get("full_name", "").strip()
        phone = request.POST.get("phone", "").strip()
        email = request.POST.get("email", "").strip().lower()
        mess_code = request.POST.get("mess_code", "").strip()

        password = request.POST.get("password", "")
        confirm_password = request.POST.get("confirm_password", "")

        form_data = {
            "full_name": full_name,
            "phone": phone,
            "email": email,
            "mess_code": mess_code,
        }

        if not full_name:
            errors.append("Please enter your full name.")

        cleaned_phone = re.sub(r"[\s-]", "", phone)

        if not re.fullmatch(r"(?:\+91)?[6-9][0-9]{9}", cleaned_phone):
            errors.append("Please enter a valid 10-digit Indian mobile number.")

        if not email:
            errors.append("Please enter your email address.")
        else:
            try:
                validate_email(email)
            except ValidationError:
                errors.append("Please enter a valid email address.")

        if not mess_code:
            errors.append("Please enter your mess registration code.")

        if len(password) < 8:
            errors.append("Password must contain at least 8 characters.")

        if password != confirm_password:
            errors.append("Password and confirm password do not match.")

    return render(
        request,
        "user/register.html",
        {
            "errors": errors,
            "form_data": form_data,
        }
    )


def login_page(request):
    """
    Display the customer login page.

    Actual password verification will be added later.
    """
    return render(request, "user/login.html")


def dashboard_page(request):
    """
    Display the customer dashboard.
    """
    return render(request, "user/dashboard.html")


def profile_page(request):
    """
    Display the customer profile page.
    """
    return render(request, "user/profile.html")