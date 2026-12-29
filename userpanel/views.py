from datetime import datetime

from bson import ObjectId
from django.shortcuts import render, redirect

from userpanel.repositories.authentication import (
    authenticate_customer,
    get_current_customer,
)
from userpanel.repositories.subscriptions import (
    get_customer_active_subscription,
)
from userpanel.repositories.preferences import save_service_preference

CUSTOMER_SESSION_KEY = "customer_user_id"


def customer_login(request):
    if request.method == "GET":
        return render(request, "user/login.html")

    if request.method != "POST":
        return redirect("customer_login")

    email = request.POST.get("email", "")
    password = request.POST.get("password", "")

    customer = authenticate_customer(email, password)

    if not customer:
        return render(
            request,
            "user/login.html",
            {"error": "Invalid email or password, or account is inactive."},
            status=401,
        )

    request.session.cycle_key()
    request.session[CUSTOMER_SESSION_KEY] = customer["user_id"]
    request.session.set_expiry(3600)

    return redirect("customer_dashboard")


def customer_dashboard(request):
    customer_id = request.session.get(CUSTOMER_SESSION_KEY)

    if not customer_id:
        return redirect("customer_login")

    customer = get_current_customer(customer_id)

    if not customer:
        request.session.pop(CUSTOMER_SESSION_KEY, None)
        return redirect("customer_login")

    subscription = get_customer_active_subscription(
        ObjectId(customer["user_id"]),
        ObjectId(customer["mess_id"]),
    )

    return render(
        request,
        "user/dashboard.html",
        {
            "customer": customer,
            "customer_id": customer["user_id"],
            "subscription": subscription,
            "credit_balance": float(customer.get("credit_balance", 0) or 0),
        },
    )


def customer_logout(request):
    if request.method != "POST":
        return redirect("customer_dashboard")

    request.session.pop(CUSTOMER_SESSION_KEY, None)
    return redirect("customer_login")


def customer_meal_preferences(request):
    customer_id = request.session.get(CUSTOMER_SESSION_KEY)

    if not customer_id:
        return redirect("customer_login")

    customer = get_current_customer(customer_id)

    if not customer:
        request.session.pop(CUSTOMER_SESSION_KEY, None)
        return redirect("customer_login")

    context = {"customer": customer}

    if request.method == "GET":
        return render(request, "user/meal_preferences.html", context)

    if request.method != "POST":
        return redirect("customer_meal_preferences")

    date_text = request.POST.get("service_date", "").strip()
    meal_type = request.POST.get("meal_type", "").strip().upper()
    service_method = request.POST.get("service_method", "").strip().upper()
    delivery_address = request.POST.get("delivery_address", "").strip()

    try:
        service_date = datetime.strptime(date_text, "%Y-%m-%d").date()
    except ValueError:
        context["error"] = "Please select a valid service date."
        return render(request, "user/meal_preferences.html", context, status=400)

    if meal_type not in {"BREAKFAST", "LUNCH", "DINNER"}:
        context["error"] = "Please select a valid meal."
        return render(request, "user/meal_preferences.html", context, status=400)

    if service_method not in {"PICKUP", "DELIVERY"}:
        context["error"] = "Please select Pickup or Delivery."
        return render(request, "user/meal_preferences.html", context, status=400)

    success, message = save_service_preference(
        customer_id=ObjectId(customer["user_id"]),
        mess_id=ObjectId(customer["mess_id"]),
        service_date=service_date,
        meal_type=meal_type,
        service_method=service_method,
        delivery_address=delivery_address,
    )

    if success:
        context["success"] = message
    else:
        context["error"] = message

    return render(request, "user/meal_preferences.html", context)
