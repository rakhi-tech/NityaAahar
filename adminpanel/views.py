from datetime import date

from bson import ObjectId
from decimal import Decimal, InvalidOperation
from pymongo.errors import PyMongoError

from django.shortcuts import render, redirect
from django.utils import timezone
from django.views.decorators.http import require_POST

from django.http import JsonResponse

from adminpanel.mongodb import db
from adminpanel.services.billing import generate_subscription_bill
from adminpanel.repositories.payments import record_payment, get_bill_payment_history
from adminpanel.services.meal_calculation import get_daily_meal_counts
from adminpanel.repositories.daily_menus import save_daily_menu
from adminpanel.repositories.notifications import send_notification
from adminpanel.services.tiffin_generation import generate_tiffin_records
from adminpanel.repository import get_dashboard_counts, get_platform_dashboard_counts
from adminpanel.repositories.reports import (
    get_customer_report,
    get_subscription_report,
    get_billing_report,
    get_payment_report,
    get_tiffin_report,
    get_credit_report,
)

from adminpanel.auth_utils import (
    authenticate_admin,
    start_admin_session,
    get_current_admin,
    admin_required,
    end_admin_session,
)


def admin_login(request):
    """Redirect the legacy admin login URL to common login."""
    return redirect("/login/")


@require_POST
def admin_logout(request):
    end_admin_session(request)
    return redirect("admin_login")


@admin_required
def dashboard(request):
    admin_user = request.admin_user
    mess_id = admin_user.get("mess_id")

    from django.utils import timezone

    today = timezone.localdate()

    tiffin_generation_message = request.session.pop(
        "tiffin_generation_message", ""
    )

    context = {
        "tiffin_generation_message": tiffin_generation_message,
        "admin_user": admin_user,
        "total_customers": 0,
        "total_staff": 0,
        "active_subscriptions": 0,
        "pending_pause_requests": 0,
        "total_plans": 0,
        "total_bills": 0,
        "total_payments": 0,
        "today_meal_counts": {
            "BREAKFAST": 0,
            "LUNCH": 0,
            "DINNER": 0,
        },
        "today_total_meals": 0,
        "pickup_count": 0,
        "delivery_count": 0,
        "today_date": today,
        "dashboard_error": "",
        "meal_count_error": "",
    }

    if admin_user.get("role") == "SUPER_ADMIN":
        platform_counts = get_platform_dashboard_counts()

        return render(
            request,
            "admin/super_admin_dashboard.html",
            {
                "admin_user": admin_user,
                "platform_counts": platform_counts,
            },
        )

    if not mess_id:
        context["dashboard_error"] = (
            "Your administrator account is not linked to a mess."
        )
        return render(
            request,
            "admin/dashboard.html",
            context,
            status=403,
        )

    try:
        counts = get_dashboard_counts(mess_id)

        if counts is None:
            context["dashboard_error"] = "Invalid mess account."
        else:
            context["total_customers"] = counts["customers"]
            context["total_staff"] = counts["staff"]
            context["active_subscriptions"] = counts["active_subscriptions"]
            context["pending_pause_requests"] = counts["pending_pause_requests"]
            context["total_plans"] = counts["plans"]
            context["total_bills"] = counts["bills"]
            context["total_payments"] = counts["payments"]

    except PyMongoError:
        context["dashboard_error"] = (
            "Unable to load dashboard statistics. Please try again."
        )

    try:
        meal_data = get_daily_meal_counts(mess_id, today)
        context["today_meal_counts"] = meal_data["meal_counts"]
        context["today_total_meals"] = meal_data["total_meals"]

    except (PyMongoError, ValueError, TypeError):
        context["meal_count_error"] = (
            "Today's meal counts are currently unavailable."
        )

    return render(request, "admin/dashboard.html", context)


@admin_required
@require_POST
def generate_today_tiffins(request):
    admin_user = request.admin_user
    role = admin_user.get("role")
    mess_id = admin_user.get("mess_id")

    if role not in {"MESS_OWNER", "STAFF"}:
        request.session["tiffin_generation_message"] = (
            "You do not have permission to generate tiffin records."
        )
        return redirect("dashboard")

    if not mess_id:
        request.session["tiffin_generation_message"] = (
            "Your account is not linked to a mess."
        )
        return redirect("dashboard")

    try:
        result = generate_tiffin_records(
            mess_id=mess_id,
            service_date=timezone.localdate(),
        )

        request.session["tiffin_generation_message"] = (
            f"Tiffin generation completed. "
            f"Created: {result['created']}, "
            f"Skipped: {result['skipped']}, "
            f"Invalid: {result['invalid']}."
        )

    except (ValueError, PyMongoError):
        request.session["tiffin_generation_message"] = (
            "Unable to generate tiffin records. Please try again."
        )

    return redirect("dashboard")


@admin_required
def users_page(request):
    admin_user = request.admin_user
    mess_id = admin_user.get("mess_id")

    if not mess_id:
        return render(
            request,
            "admin/users.html",
            {
                "admin_user": admin_user,
                "customers": [],
                "total_customers": 0,
                "active_customers": 0,
                "inactive_customers": 0,
                "database_error": "Your account is not linked to a mess.",
            },
            status=403,
        )

    try:
        customer_query = {
            "role": "CUSTOMER",
            "mess_id": ObjectId(mess_id),
        }

        customer_records = list(
            db.users.find(
                customer_query,
                {
                    "_id": 1,
                    "full_name": 1,
                    "email": 1,
                    "phone": 1,
                    "status": 1,
                    "plan": 1,
                    "created_at": 1,
                },
            ).sort("created_at", -1)
        )

        customers = []

        for index, customer in enumerate(customer_records, start=1):
            status = customer.get("status", "INACTIVE")

            customers.append(
                {
                    "serial": index,
                    "id": str(customer["_id"]),
                    "name": customer.get("full_name", "Not provided"),
                    "email": customer.get("email", "Not provided"),
                    "phone": customer.get("phone", "Not provided"),
                    "plan": customer.get("plan", "Not provided"),
                    "status": status,
                    "status_display": status.replace("_", " ").title(),
                }
            )

        total_customers = len(customers)
        active_customers = sum(
            1 for customer in customers
            if customer["status"] == "ACTIVE"
        )

        inactive_customers = total_customers - active_customers

        return render(
            request,
            "admin/users.html",
            {
                "admin_user": admin_user,
                "customers": customers,
                "total_customers": total_customers,
                "active_customers": active_customers,
                "inactive_customers": inactive_customers,
            },
        )

    except PyMongoError:
        return render(
            request,
            "admin/users.html",
            {
                "admin_user": admin_user,
                "customers": [],
                "total_customers": 0,
                "active_customers": 0,
                "inactive_customers": 0,
                "database_error": (
                    "Unable to load customers. Please try again later."
                ),
            },
            status=503,
        )



@admin_required
def customer_detail(request, customer_id):
    admin_user = request.admin_user
    mess_id = admin_user.get("mess_id")

    if not mess_id:
        return render(
            request,
            "admin/customer_detail.html",
            {"database_error": "Your account is not linked to a mess."},
            status=403,
        )

    try:
        customer_object_id = ObjectId(customer_id)
        mess_object_id = ObjectId(mess_id)

        customer = db.users.find_one(
            {
                "_id": customer_object_id,
                "mess_id": mess_object_id,
                "role": "CUSTOMER",
            },
            {
                "password": 0,
            },
        )

        if not customer:
            return render(
                request,
                "admin/customer_detail.html",
                {"not_found": True},
                status=404,
            )

        context = {
            "admin_user": admin_user,
            "customer": {
                "id": str(customer["_id"]),
                "name": customer.get("full_name", "Not provided"),
                "email": customer.get("email", "Not provided"),
                "phone": customer.get("phone", "Not provided"),
                "role": customer.get("role", "CUSTOMER"),
                "status": customer.get("status", "UNKNOWN"),
                "created_at": customer.get("created_at"),
            },
        }

        return render(request, "admin/customer_detail.html", context)

    except (PyMongoError, ValueError, TypeError):
        return render(
            request,
            "admin/customer_detail.html",
            {"database_error": "Unable to load customer details. Please try again."},
            status=503,
        )

@admin_required
def plans_page(request):
    admin_user = request.admin_user
    mess_id = admin_user.get("mess_id")

    context = {
        "admin_user": admin_user,
        "plans": [],
        "total_plans": 0,
        "form_error": "",
        "form_success": "",
    }

    if not mess_id:
        context["database_error"] = "Your account is not linked to a mess."
        return render(request, "admin/plans.html", context, status=403)

    try:
        mess_object_id = ObjectId(mess_id)

        if request.method == "POST":
            if admin_user.get("role") != "MESS_OWNER":
                return redirect("plans")

            plan_name = request.POST.get("plan_name", "").strip()
            description = request.POST.get("description", "").strip()
            price_text = request.POST.get("price", "").strip()
            duration_text = request.POST.get("duration_days", "").strip()
            selected_meals = request.POST.getlist("meals_included")

            allowed_meals = {"BREAKFAST", "LUNCH", "DINNER"}

            if not plan_name or len(plan_name) > 100:
                context["form_error"] = "Enter a plan name (maximum 100 characters)."
            elif len(description) > 500:
                context["form_error"] = "Description cannot exceed 500 characters."
            elif not selected_meals or not set(selected_meals).issubset(allowed_meals):
                context["form_error"] = "Select at least one valid meal."
            else:
                try:
                    price = Decimal(price_text)
                    duration_days = int(duration_text)

                    if not price.is_finite() or price <= 0 or price > Decimal("10000000"):
                        raise ValueError

                    if duration_days < 1 or duration_days > 3650:
                        raise ValueError

                except (InvalidOperation, ValueError, TypeError):
                    context["form_error"] = (
                        "Enter a valid positive price and duration (1 to 3650 days)."
                    )

            if not context["form_error"]:
                new_plan = {
                    "mess_id": mess_object_id,
                    "plan_name": plan_name,
                    "description": description,
                    "price": float(price),
                    "duration_days": duration_days,
                    "meals_included": [
                        meal for meal in ["BREAKFAST", "LUNCH", "DINNER"]
                        if meal in selected_meals
                    ],
                    "status": "ACTIVE",
                    "created_at": timezone.now(),
                }

                db.plans.insert_one(new_plan)
                return redirect("plans")

        plans = list(
            db.plans.find(
                {"mess_id": mess_object_id}
            ).sort("created_at", -1)
        )

        for plan in plans:
            plan["id"] = str(plan["_id"])
            plan["plan_name"] = plan.get("plan_name", "Unnamed Plan")
            plan["description"] = plan.get("description", "")
            plan["price"] = plan.get("price", 0)
            plan["duration_days"] = plan.get("duration_days", 0)
            plan["meals_included"] = plan.get("meals_included", [])
            plan["status"] = plan.get("status", "INACTIVE")

        context["plans"] = plans
        context["total_plans"] = len(plans)

        return render(request, "admin/plans.html", context)

    except (PyMongoError, ValueError, TypeError):
        context["database_error"] = "Unable to process meal plans. Please try again."
        return render(request, "admin/plans.html", context, status=503)

@admin_required
@require_POST
def toggle_plan_status(request, plan_id):
    admin_user = request.admin_user
    mess_id = admin_user.get("mess_id")

    if admin_user.get("role") != "MESS_OWNER":
        return redirect("plans")

    if not mess_id:
        return redirect("plans")

    try:
        plan_object_id = ObjectId(plan_id)
        mess_object_id = ObjectId(mess_id)

        plan = db.plans.find_one({
            "_id": plan_object_id,
            "mess_id": mess_object_id,
        })

        if not plan:
            return redirect("plans")

        current_status = plan.get("status", "INACTIVE")

        if current_status == "ACTIVE":
            new_status = "INACTIVE"
        elif current_status == "INACTIVE":
            new_status = "ACTIVE"
        else:
            return redirect("plans")

        db.plans.update_one(
            {
                "_id": plan_object_id,
                "mess_id": mess_object_id,
                "status": current_status,
            },
            {"$set": {"status": new_status}},
        )

    except (PyMongoError, ValueError, TypeError):
        pass

    return redirect("plans")

@admin_required
def test_api(request):
    return JsonResponse({"message": "API Working Successfully"})


@admin_required
def subscriptions_page(request):
    admin_user = request.admin_user
    mess_id = admin_user.get("mess_id")

    context = {
        "admin_user": admin_user,
        "subscriptions": [],
        "total_subscriptions": 0,
        "active_subscriptions": 0,
        "inactive_subscriptions": 0,
    }

    if not mess_id:
        context["database_error"] = "Your account is not linked to a mess."
        return render(request, "admin/subscriptions.html", context, status=403)

    try:
        mess_object_id = ObjectId(mess_id)

        records = list(
            db.subscriptions.find(
                {"mess_id": mess_object_id}
            ).sort("created_at", -1).limit(100)
        )

        subscriptions = []

        for record in records:
            customer = db.users.find_one(
                {
                    "_id": record.get("customer_id"),
                    "mess_id": mess_object_id,
                    "role": "CUSTOMER",
                },
                {
                    "password": 0,
                },
            )

            plan = db.plans.find_one(
                {
                    "_id": record.get("plan_id"),
                    "mess_id": mess_object_id,
                }
            )

            status = record.get("status", "UNKNOWN")

            subscriptions.append({
                "id": str(record["_id"]),
                "customer_name": (
                    customer.get("full_name", "Unknown Customer")
                    if customer else "Unknown Customer"
                ),
                "customer_email": (
                    customer.get("email", "Not available")
                    if customer else "Not available"
                ),
                "plan_name": (
                    plan.get("plan_name", "Unknown Plan")
                    if plan else "Unknown Plan"
                ),
                "start_date": record.get("start_date"),
                "end_date": record.get("end_date"),
                "status": status,
                "status_display": status.replace("_", " ").title(),
            })

        context["subscriptions"] = subscriptions
        context["total_subscriptions"] = len(subscriptions)
        context["active_subscriptions"] = sum(
            1 for item in subscriptions if item["status"] == "ACTIVE"
        )
        context["inactive_subscriptions"] = (
            len(subscriptions) - context["active_subscriptions"]
        )

    except (PyMongoError, ValueError, TypeError):
        context["database_error"] = (
            "Unable to load subscriptions. Please try again later."
        )
        return render(
            request,
            "admin/subscriptions.html",
            context,
            status=503,
        )

    return render(request, "admin/subscriptions.html", context)


@admin_required
def assign_subscription_page(request):
    admin_user = request.admin_user

    if admin_user.get("role") != "MESS_OWNER":
        return redirect("subscriptions")

    mess_id = admin_user.get("mess_id")

    if not mess_id:
        return redirect("subscriptions")

    context = {
        "admin_user": admin_user,
        "customers": [],
        "plans": [],
        "assignment_error": "",
        "today": timezone.localdate().isoformat(),
    }

    try:
        mess_object_id = ObjectId(mess_id)

        customers = list(db.users.find({
            "mess_id": mess_object_id,
            "role": "CUSTOMER",
            "status": "ACTIVE",
        }, {"password": 0}).sort("full_name", 1))

        plans = list(db.plans.find({
            "mess_id": mess_object_id,
            "status": "ACTIVE",
        }).sort("plan_name", 1))

        context["customers"] = [
            {
                "id": str(customer["_id"]),
                "full_name": customer.get("full_name", "Unnamed Customer"),
                "email": customer.get("email", ""),
            }
            for customer in customers
        ]

        context["plans"] = [
            {
                "id": str(plan["_id"]),
                "plan_name": plan.get("plan_name", "Unnamed Plan"),
                "price": plan.get("price", 0),
                "duration_days": plan.get("duration_days", 0),
            }
            for plan in plans
        ]

        if request.method == "POST":
            customer_id = ObjectId(request.POST.get("customer_id", ""))
            plan_id = ObjectId(request.POST.get("plan_id", ""))
            start_date = date.fromisoformat(
                request.POST.get("start_date", "")
            )

            if start_date < timezone.localdate():
                raise ValueError("Start date cannot be in the past.")

            customer = db.users.find_one({
                "_id": customer_id,
                "mess_id": mess_object_id,
                "role": "CUSTOMER",
                "status": "ACTIVE",
            })

            plan = db.plans.find_one({
                "_id": plan_id,
                "mess_id": mess_object_id,
                "status": "ACTIVE",
            })

            if not customer or not plan:
                raise ValueError("Invalid customer or meal plan.")

            duration = int(plan.get("duration_days", 0))

            if not 1 <= duration <= 3650:
                raise ValueError("Invalid plan duration.")

            end_date = start_date + timedelta(days=duration - 1)
            tz = timezone.get_current_timezone()

            start_datetime = timezone.make_aware(
                datetime.combine(start_date, time.min), tz
            )
            end_datetime = timezone.make_aware(
                datetime.combine(end_date, time.max), tz
            )

            overlap = db.subscriptions.find_one({
                "customer_id": customer_id,
                "mess_id": mess_object_id,
                "status": "ACTIVE",
                "start_date": {"$lte": end_datetime},
                "end_date": {"$gte": start_datetime},
            })

            if overlap:
                raise ValueError(
                    "Customer already has an overlapping active subscription."
                )

            db.subscriptions.insert_one({
                "customer_id": customer_id,
                "mess_id": mess_object_id,
                "plan_id": plan_id,
                "start_date": start_datetime,
                "end_date": end_datetime,
                "status": "ACTIVE",
                "created_at": timezone.now(),
                "created_by": ObjectId(admin_user["user_id"]),
            })

            return redirect("subscriptions")

    except (InvalidId, ValueError, TypeError) as error:
        context["assignment_error"] = str(error)
    except PyMongoError:
        context["assignment_error"] = (
            "Database error. Please try again."
        )

    return render(request, "admin/assign_subscription.html", context)

@admin_required
def pause_requests_page(request):
    admin_user = request.admin_user

    if admin_user.get("role") not in {"MESS_OWNER", "STAFF"}:
        return redirect("dashboard")

    mess_id = admin_user.get("mess_id")

    context = {
        "admin_user": admin_user,
        "pause_requests": [],
        "total_requests": 0,
        "pending_requests": 0,
        "approved_requests": 0,
        "rejected_requests": 0,
    }

    if not mess_id:
        context["database_error"] = "Your account is not linked to a mess."
        return render(request, "admin/pause_requests.html", context, status=403)

    try:
        mess_object_id = ObjectId(mess_id)

        records = list(
            db.pause_requests.find(
                {"mess_id": mess_object_id}
            ).sort("created_at", -1).limit(100)
        )

        requests_list = []

        for record in records:
            customer = db.users.find_one(
                {
                    "_id": ObjectId(record.get("customer_id", "")),
                    "mess_id": ObjectId(mess_id),
                    "role": "CUSTOMER",
                },
                {"password": 0},
            )

            request_type = record.get("request_type") or record.get("type", "UNKNOWN")
            status = record.get("status", "UNKNOWN")

            requests_list.append({
                "id": str(record.get("_id", "")),
                "customer_name": (
                    customer.get("full_name", "Unknown Customer")
                    if customer else "Unknown Customer"
                ),
                "customer_email": (
                    customer.get("email", "Not available")
                    if customer else "Not available"
                ),
                "request_type": request_type,
                "request_type_display": request_type.title(),
                "start_date": record.get("start_date"),
                "end_date": record.get("end_date"),
                "effective_date": record.get("effective_date"),
                "reason": record.get("reason", "?"),
                "status": status,
                "status_display": status.replace("_", " ").title(),
                "created_at": record.get("created_at"),
            })

        context["pause_requests"] = requests_list
        context["total_requests"] = len(requests_list)
        context["pending_requests"] = sum(
            1 for item in requests_list if item["status"] == "PENDING"
        )
        context["approved_requests"] = sum(
            1 for item in requests_list if item["status"] == "APPROVED"
        )
        context["rejected_requests"] = sum(
            1 for item in requests_list if item["status"] == "REJECTED"
        )

    except (PyMongoError, ValueError, TypeError):
        context["database_error"] = (
            "Unable to load pause requests. Please try again later."
        )
        return render(
            request,
            "admin/pause_requests.html",
            context,
            status=503,
        )

    return render(request, "admin/pause_requests.html", context)

@admin_required
@require_POST
def review_pause_request(request, request_id):
    admin_user = request.admin_user

    if admin_user.get("role") not in {"MESS_OWNER", "STAFF"}:
        return redirect("pause_requests")

    try:
        request_object_id = ObjectId(request_id)
        mess_object_id = ObjectId(admin_user.get("mess_id"))
    except (ValueError, TypeError):
        return redirect("pause_requests")

    decision = request.POST.get("decision", "").strip().upper()

    if decision not in {"APPROVE", "REJECT"}:
        return redirect("pause_requests")

    try:
        pause_request = db.pause_requests.find_one({
            "_id": request_object_id,
            "mess_id": mess_object_id,
            "status": "PENDING",
        })

        if not pause_request:
            return redirect("pause_requests")

        new_status = "APPROVED" if decision == "APPROVE" else "REJECTED"
        reviewed_at = timezone.now()

        if decision == "APPROVE" and (pause_request.get("request_type") or pause_request.get("type")) == "PAUSE":
            from datetime import datetime, timedelta, timezone as dt_timezone

            mess = db.messes.find_one({"_id": mess_object_id})
            cutoff_value = mess.get("pause_cutoff_time") if mess else None

            if not cutoff_value:
                return redirect("pause_requests")

            cutoff_time = datetime.strptime(cutoff_value, "%H:%M").time()
            start_date = datetime.strptime(
                pause_request.get("start_date", ""), "%Y-%m-%d"
            ).date()

            created_at = pause_request.get("created_at")

            if not isinstance(created_at, datetime):
                return redirect("pause_requests")

            # PyMongo returns naive BSON datetimes in UTC by default.
            if created_at.tzinfo is None:
                created_at = created_at.replace(tzinfo=dt_timezone.utc)

            local_created_at = timezone.localtime(created_at)

            deadline_date = start_date - timedelta(days=1)
            deadline = timezone.make_aware(
                datetime.combine(deadline_date, cutoff_time)
            )

            if local_created_at > deadline:
                return redirect("pause_requests")

        elif decision == "APPROVE" and (
            pause_request.get("request_type") or pause_request.get("type")
        ) == "RESUME":

            from datetime import date, datetime

            effective_date = pause_request.get("effective_date")

            if not isinstance(effective_date, str):
                return redirect("pause_requests")

            try:
                effective_date = date.fromisoformat(effective_date)
            except ValueError:
                return redirect("pause_requests")

            customer_id = pause_request.get("customer_id")

            if not isinstance(customer_id, ObjectId):
                return redirect("pause_requests")

            subscription = db.subscriptions.find_one({
                "mess_id": mess_object_id,
                "customer_id": customer_id,
                "status": "ACTIVE",
            })

            if not subscription:
                return redirect("pause_requests")

            def parse_subscription_date(value):
                if isinstance(value, datetime):
                    return value.date()
                if isinstance(value, date):
                    return value
                if isinstance(value, str):
                    try:
                        return date.fromisoformat(value)
                    except ValueError:
                        return None
                return None

            subscription_start = parse_subscription_date(
                subscription.get("start_date")
            )
            subscription_end = parse_subscription_date(
                subscription.get("end_date")
            )

            if (
                not subscription_start
                or not subscription_end
                or not subscription_start <= effective_date <= subscription_end
            ):
                return redirect("pause_requests")

        result = db.pause_requests.update_one(
            {
                "_id": request_object_id,
                "mess_id": mess_object_id,
                "status": "PENDING",
            },
            {
                "$set": {
                    "status": new_status,
                    "reviewed_by": ObjectId(admin_user["user_id"]),
                    "reviewed_at": reviewed_at,
                    "updated_at": reviewed_at,
                }
            },
        )

        if result.modified_count != 1:
            return redirect("pause_requests")

    except (PyMongoError, ValueError, TypeError):
        return redirect("pause_requests")

    return redirect("pause_requests")


# ---------------- PICKUP & DELIVERY ----------------

from bson.errors import InvalidId
from datetime import datetime, time, timedelta


@admin_required
def pickup_delivery_page(request):
    admin_user = request.admin_user

    if admin_user.get("role") not in {"MESS_OWNER", "STAFF"}:
        return redirect("dashboard")

    mess_id = admin_user.get("mess_id")
    if not mess_id:
        return redirect("dashboard")

    try:
        mess_object_id = ObjectId(mess_id)
    except (InvalidId, TypeError):
        return redirect("dashboard")

    selected_date = request.GET.get("service_date", date.today().isoformat())

    try:
        date.fromisoformat(selected_date)
    except ValueError:
        selected_date = date.today().isoformat()

    records = list(
        db.tiffin_records.find({
            "mess_id": mess_object_id,
            "service_date": selected_date,
        }).sort("meal_type", 1).limit(200)
    )

    pickup_records = []
    delivery_records = []

    for record in records:
        customer = db.users.find_one({
            "_id": record.get("customer_id"),
            "mess_id": mess_object_id,
            "role": "CUSTOMER",
        })

        if not customer:
            continue

        item = {
            "record_id": str(record["_id"]),
            "customer_name": customer.get("full_name", "Customer"),
            "customer_email": customer.get("email", ""),
            "delivery_address": record.get("delivery_address", ""),
            "service_date": record.get("service_date", ""),
            "meal_type": record.get("meal_type", ""),
            "service_method": record.get("service_method", ""),
            "tiffin_status": record.get("tiffin_status", "PENDING"),
            "delivery_status": record.get("delivery_status", "PENDING"),
        }

        if item["service_method"] == "PICKUP":
            pickup_records.append(item)
        elif item["service_method"] == "DELIVERY":
            delivery_records.append(item)

    context = {
        "admin_user": admin_user,
        "selected_date": selected_date,
        "pickup_records": pickup_records,
        "delivery_records": delivery_records,
        "pickup_count": len(pickup_records),
        "delivery_count": len(delivery_records),
    }

    return render(request, "admin/pickup_delivery.html", context)


# ---------------- START DELIVERY ----------------

@admin_required
@require_POST
def start_delivery(request, record_id):
    admin_user = request.admin_user

    if admin_user.get("role") not in {"MESS_OWNER", "STAFF"}:
        return redirect("pickup_delivery")

    try:
        record_object_id = ObjectId(record_id)
        mess_object_id = ObjectId(admin_user["mess_id"])

        db.tiffin_records.update_one(
            {
                "_id": record_object_id,
                "mess_id": mess_object_id,
                "service_method": "DELIVERY",
                "delivery_status": "PENDING",
                "tiffin_status": "PENDING",
            },
            {
                "$set": {
                    "delivery_status": "OUT_FOR_DELIVERY",
                    "updated_at": timezone.now(),
                }
            },
        )

    except (InvalidId, ValueError, TypeError, PyMongoError):
        return redirect("pickup_delivery")

    return redirect(
        f"/pickup-delivery/?service_date="
        f"{request.POST.get('service_date', date.today().isoformat())}"
    )


# ---------------- DELIVERY STATUS UPDATE ----------------

@admin_required
@require_POST
def update_delivery_status(request, record_id):
    admin_user = request.admin_user

    if admin_user.get("role") not in {"MESS_OWNER", "STAFF"}:
        return redirect("pickup_delivery")

    selected_date = request.POST.get(
        "service_date",
        date.today().isoformat()
    )

    try:
        date.fromisoformat(selected_date)
        record_object_id = ObjectId(record_id)
        mess_object_id = ObjectId(admin_user["mess_id"])

        db.tiffin_records.update_one(
            {
                "_id": record_object_id,
                "mess_id": mess_object_id,
                "service_method": "DELIVERY",
                "delivery_status": "OUT_FOR_DELIVERY",
                "tiffin_status": "PENDING",
            },
            {
                "$set": {
                    "delivery_status": "DELIVERED",
                    "updated_at": timezone.now(),
                }
            },
        )

    except (InvalidId, ValueError, TypeError, PyMongoError):
        selected_date = date.today().isoformat()

    return redirect(
        f"/pickup-delivery/?service_date={selected_date}"
    )


# ---------------- TIFFIN COLLECTION STATUS UPDATE ----------------

@admin_required
@require_POST
def update_tiffin_collection_status(request, record_id):
    admin_user = request.admin_user

    if admin_user["role"] not in {"MESS_OWNER", "STAFF"}:
        return redirect("pickup_delivery")

    try:
        record_object_id = ObjectId(record_id)
        mess_object_id = ObjectId(admin_user["mess_id"])

        result = db.tiffin_records.update_one(
            {
                "_id": record_object_id,
                "mess_id": mess_object_id,
                "tiffin_status": "PENDING",
                "$or": [
                    {"service_method": "PICKUP"},
                    {
                        "service_method": "DELIVERY",
                        "delivery_status": "DELIVERED",
                    },
                ],
            },
            {
                "$set": {
                    "tiffin_status": "COLLECTED",
                    "updated_at": timezone.now(),
                }
            },
        )

        if result.modified_count != 1:
            return redirect("pickup_delivery")

    except (InvalidId, ValueError, TypeError, PyMongoError):
        return redirect(f"/pickup-delivery/?service_date={request.POST.get('service_date', '')}")

    selected_date = request.POST.get("service_date", "")
    if not selected_date:
        selected_date = date.today().isoformat()

    return redirect(f"/pickup-delivery/?service_date={selected_date}")


# ---------------- BILLING PAGE ----------------

@admin_required
def billing_page(request):
    admin_user = request.admin_user

    if admin_user["role"] not in {"MESS_OWNER", "SUPER_ADMIN"}:
        return redirect("dashboard")

    try:
        if admin_user["role"] == "SUPER_ADMIN":
            bills = list(
                db.bills.find().sort("created_at", -1).limit(100)
            )
        else:
            mess_object_id = ObjectId(admin_user["mess_id"])
            bills = list(
                db.bills.find({
                    "mess_id": mess_object_id
                }).sort("created_at", -1).limit(100)
            )

    except (InvalidId, ValueError, TypeError, PyMongoError):
        bills = []

    # Expose MongoDB bill IDs to Django templates.
    for bill in bills:
        bill["id"] = str(bill["_id"])
        bill["payments"] = get_bill_payment_history(
            bill["id"],
            mess_id=bill.get("mess_id"),
        )

    total_bills = len(bills)
    total_amount = sum(float(bill.get("amount", 0)) for bill in bills)
    paid_amount = sum(float(bill.get("paid_amount", 0)) for bill in bills)
    pending_amount = sum(float(bill.get("pending_amount", 0)) for bill in bills)

    try:
        if admin_user["role"] == "SUPER_ADMIN":
            subscriptions = list(
                db.subscriptions.find({
                    "status": "ACTIVE"
                }).sort("start_date", -1).limit(100)
            )
        else:
            subscriptions = list(
                db.subscriptions.find({
                    "mess_id": ObjectId(admin_user["mess_id"]),
                    "status": "ACTIVE"
                }).sort("start_date", -1).limit(100)
            )

        for subscription in subscriptions:
            subscription["subscription_id"] = str(subscription["_id"])

            customer = db.users.find_one({
                "_id": subscription.get("customer_id"),
                "mess_id": subscription.get("mess_id"),
                "role": "CUSTOMER"
            })
            plan = db.plans.find_one({
                "_id": subscription.get("plan_id"),
                "mess_id": subscription.get("mess_id")
            })

            subscription["customer_name"] = (
                customer.get("full_name", "Unknown") if customer else "Unknown"
            )
            subscription["plan_name"] = (
                plan.get("plan_name", "Unknown") if plan else "Unknown"
            )
            subscription["bill_exists"] = db.bills.find_one({
                "mess_id": subscription.get("mess_id"),
                "subscription_id": subscription["_id"]
            }) is not None

    except (InvalidId, ValueError, TypeError, PyMongoError):
        subscriptions = []

    context = {
        "bills": bills,
        "subscriptions": subscriptions,
        "total_bills": total_bills,
        "total_amount": total_amount,
        "paid_amount": paid_amount,
        "pending_amount": pending_amount,
    }

    return render(request, "admin/billing.html", context)


# ---------------- GENERATE CUSTOMER BILL ----------------

@admin_required
@require_POST
def generate_bill_view(request, subscription_id):
    admin_user = request.admin_user

    if admin_user["role"] not in {"MESS_OWNER", "SUPER_ADMIN"}:
        return redirect("billing")

    success, message, bill = generate_subscription_bill(
        subscription_id,
        admin_user,
    )

    request.session["billing_message"] = message
    request.session["billing_message_type"] = (
        "success" if success else "error"
    )

    return redirect("billing")



# ---------------- RECORD CUSTOMER PAYMENT ----------------

@admin_required
@require_POST
def record_payment_view(request, bill_id):
    admin_user = request.admin_user

    if admin_user["role"] not in {"MESS_OWNER", "SUPER_ADMIN"}:
        request.session["billing_message"] = (
            "You do not have permission to record payments."
        )
        request.session["billing_message_type"] = "error"
        return redirect("billing")

    amount = request.POST.get("amount", "")
    payment_method = request.POST.get("payment_method", "")
    transaction_reference = request.POST.get(
        "transaction_reference", ""
    )
    notes = request.POST.get("notes", "")

    success, message, payment = record_payment(
        bill_id=bill_id,
        admin_user=admin_user,
        amount=amount,
        payment_method=payment_method,
        transaction_reference=transaction_reference,
        notes=notes,
    )

    request.session["billing_message"] = message
    request.session["billing_message_type"] = (
        "success" if success else "error"
    )

    return redirect("billing")





# ---------------- TIFFIN COLLECTION PAGE ----------------

@admin_required
def tiffin_collection_page(request):
    admin_user = request.admin_user

    if admin_user["role"] not in {"MESS_OWNER", "STAFF"}:
        return redirect("dashboard")

    try:
        mess_object_id = ObjectId(admin_user["mess_id"])

        records = list(
            db.tiffin_records.find({
                "mess_id": mess_object_id
            }).sort("service_date", -1).limit(200)
        )

        collection_records = []

        for record in records:
            customer = db.users.find_one({
                "_id": record.get("customer_id"),
                "mess_id": mess_object_id,
                "role": "CUSTOMER",
            })

            if not customer:
                continue

            collection_records.append({
                "record_id": str(record["_id"]),
                "customer_name": customer.get("full_name", "Customer"),
                "customer_email": customer.get("email", ""),
                "service_date": record.get("service_date", ""),
                "meal_type": record.get("meal_type", ""),
                "service_method": record.get("service_method", ""),
                "tiffin_status": record.get("tiffin_status", "PENDING"),
                "delivery_status": record.get("delivery_status", "PENDING"),
            })

    except (InvalidId, ValueError, TypeError, PyMongoError):
        collection_records = []

    pending_count = sum(1 for item in collection_records if item["tiffin_status"] == "PENDING")
    collected_count = sum(1 for item in collection_records if item["tiffin_status"] == "COLLECTED")

    context = {
        "admin_user": admin_user,
        "collection_records": collection_records,
        "pending_count": pending_count,
        "collected_count": collected_count,
    }

    return render(request, "admin/tiffin_collection.html", context)


from adminpanel.repositories.credits import get_customer_credit_history, record_credit

# ---------------- CREDIT MANAGEMENT PAGE ----------------

@admin_required
def credit_management_page(request):
    admin_user = request.admin_user

    if admin_user.get("role") != "MESS_OWNER":
        return redirect("dashboard")

    try:
        mess_id = ObjectId(admin_user["mess_id"])

        customers = list(
            db.users.find({
                "mess_id": mess_id,
                "role": "CUSTOMER",
            }).sort("full_name", 1).limit(200)
        )

        customer_records = []

        for customer in customers:
            customer_id = str(customer["_id"])
            balance = float(customer.get("credit_balance", 0) or 0)

            history = get_customer_credit_history(
                customer_id,
                str(mess_id),
                limit=5,
            )

            customer_records.append({
                "customer_id": customer_id,
                "name": customer.get("full_name", "Customer"),
                "email": customer.get("email", ""),
                "credit_balance": balance,
                "history": history,
            })

        total_credit = sum(
            item["credit_balance"] for item in customer_records
        )

    except (InvalidId, TypeError, ValueError, PyMongoError):
        customer_records = []
        total_credit = 0

    context = {
        "admin_user": admin_user,
        "customers": customer_records,
        "total_credit": total_credit,
        "customer_count": len(customer_records),
    }

    return render(request, "admin/credit_management.html", context)


# ---------------- ADD / DEBIT CUSTOMER CREDIT ----------------

@admin_required
@require_POST
def manage_customer_credit(request):
    admin_user = request.admin_user

    # Only Mess Owner can modify customer credits.
    if admin_user.get("role") != "MESS_OWNER":
        request.session["credit_message"] = (
            "Only Mess Owner can add or debit customer credits."
        )
        return redirect("credit_management")

    customer_id = request.POST.get("customer_id", "").strip()
    amount = request.POST.get("amount", "").strip()
    transaction_type = request.POST.get("transaction_type", "").strip()
    reference = request.POST.get("reference", "").strip()
    notes = request.POST.get("notes", "").strip()

    success, message, entry = record_credit(
        customer_id=customer_id,
        mess_id=admin_user.get("mess_id"),
        amount=amount,
        transaction_type=transaction_type,
        recorded_by=admin_user.get("user_id"),
        reference=reference,
        notes=notes,
    )

    request.session["credit_message"] = message

    return redirect("credit_management")

from django.utils import timezone
from django.shortcuts import render


@admin_required
def meal_planning_page(request):
    admin_user = request.admin_user

    if admin_user.get("role") not in {"MESS_OWNER", "STAFF"}:
        return redirect("dashboard")

    mess_id = admin_user.get("mess_id")
    selected_date = request.GET.get(
        "service_date",
        timezone.localdate().isoformat()
    )

    try:
        service_date = date.fromisoformat(selected_date)
    except (ValueError, TypeError):
        service_date = timezone.localdate()
        selected_date = service_date.isoformat()

    context = {
        "admin_user": admin_user,
        "selected_date": selected_date,
        "today_date": timezone.localdate().isoformat(),
        "meal_counts": {
            "BREAKFAST": 0,
            "LUNCH": 0,
            "DINNER": 0,
        },
        "total_meals": 0,
    }

    try:
        if not mess_id:
            raise ValueError("Mess account is not configured.")

        meal_data = get_daily_meal_counts(
            mess_id,
            service_date
        )

        context["meal_counts"] = meal_data["meal_counts"]
        context["total_meals"] = meal_data["total_meals"]
        context["pickup_count"] = meal_data["pickup_count"]
        context["delivery_count"] = meal_data["delivery_count"]

    except (PyMongoError, ValueError, TypeError):
        context["meal_planning_error"] = (
            "Unable to load meal planning data. Please try again."
        )

    context["daily_menu_message"] = request.session.pop(
        "daily_menu_message", ""
    )
    context["daily_menu"] = None

    try:
        context["daily_menu"] = db.daily_menus.find_one({
            "mess_id": ObjectId(str(mess_id)),
            "service_date": selected_date,
        })
    except (ValueError, TypeError, PyMongoError):
        context["daily_menu"] = None

    return render(
        request,
        "admin/meal_planning.html",
        context
    )

# Staff Management
from django.contrib.auth.hashers import make_password
from django.views.decorators.http import require_http_methods
from django.core.validators import validate_email
from django.core.exceptions import ValidationError

from adminpanel.repositories.staff import (
    get_staff_list,
    create_staff,
    update_staff_status,
)


@admin_required
def staff_management_page(request):
    admin_user = request.admin_user

    if admin_user.get("role") != "MESS_OWNER":
        return render(
            request,
            "admin/staff.html",
            {
                "admin_user": admin_user,
                "staff_list": [],
                "error": "Only the Mess Owner can manage staff accounts.",
            },
            status=403,
        )

    message = request.session.pop("staff_message", "")

    try:
        staff_list = get_staff_list(admin_user.get("mess_id"))
    except PyMongoError:
        staff_list = []
        message = "Unable to load staff accounts. Please try again."

    return render(
        request,
        "admin/staff.html",
        {
            "admin_user": admin_user,
            "staff_list": staff_list,
            "staff_message": message,
        },
    )


@admin_required
@require_POST
def create_staff_view(request):
    admin_user = request.admin_user

    if admin_user.get("role") != "MESS_OWNER":
        return redirect("dashboard")

    full_name = request.POST.get("full_name", "").strip()
    email = request.POST.get("email", "").strip().lower()
    phone = request.POST.get("phone", "").strip()
    password = request.POST.get("password", "")

    if len(password) < 8:
        request.session["staff_message"] = (
            "Password must contain at least 8 characters."
        )
        return redirect("staff_management")

    try:
        validate_email(email)
    except ValidationError:
        request.session["staff_message"] = "Enter a valid email address."
        return redirect("staff_management")

    password_hash = make_password(password)

    try:
        success, result = create_staff(
            full_name=full_name,
            email=email,
            phone=phone,
            password_hash=password_hash,
            mess_id=admin_user.get("mess_id"),
            created_by=admin_user.get("user_id"),
        )
        request.session["staff_message"] = (
            "Staff account created successfully."
            if success else result
        )
    except PyMongoError:
        request.session["staff_message"] = (
            "Unable to create staff account. Please try again."
        )

    return redirect("staff_management")


@admin_required
@require_POST
def update_staff_status_view(request, staff_id):
    admin_user = request.admin_user

    if admin_user.get("role") != "MESS_OWNER":
        return redirect("dashboard")

    status = request.POST.get("status", "")

    try:
        success, message = update_staff_status(
            staff_id=staff_id,
            mess_id=admin_user.get("mess_id"),
            status=status,
        )
        request.session["staff_message"] = message
    except PyMongoError:
        request.session["staff_message"] = (
            "Unable to update staff status. Please try again."
        )

    return redirect("staff_management")





@admin_required
def reports_page(request):
    """Display authorized mess or platform-level reports."""
    admin_user = request.admin_user
    role = admin_user.get("role")

    if role == "SUPER_ADMIN":
        mess_id = None
    elif role in {"MESS_OWNER", "STAFF"}:
        mess_id = admin_user.get("mess_id")

        if not mess_id:
            return redirect("dashboard")
    else:
        return redirect("dashboard")

    try:
        context = {
            "admin_user": admin_user,
            "customer_report": get_customer_report(mess_id),
            "subscription_report": get_subscription_report(mess_id),
            "billing_report": get_billing_report(mess_id),
            "payment_report": get_payment_report(mess_id),
            "tiffin_report": get_tiffin_report(mess_id),
            "credit_report": get_credit_report(mess_id),
        }

    except (ValueError, PyMongoError):
        return render(
            request,
            "admin/reports.html",
            {
                "admin_user": admin_user,
                "report_error": "Unable to load reports. Please try again.",
            },
            status=500,
        )

    return render(request, "admin/reports.html", context)







@admin_required
@require_POST
def save_daily_menu_view(request):
    """Save a draft or publish the daily menu for the admin's mess."""
    admin_user = request.admin_user

    if admin_user.get("role") not in {"MESS_OWNER", "STAFF"}:
        return redirect("dashboard")

    mess_id = admin_user.get("mess_id")
    service_date = request.POST.get("service_date", "").strip()
    status = request.POST.get("menu_action", "DRAFT").strip().upper()

    meals = {
        "BREAKFAST": request.POST.get("breakfast_items", "").splitlines(),
        "LUNCH": request.POST.get("lunch_items", "").splitlines(),
        "DINNER": request.POST.get("dinner_items", "").splitlines(),
    }

    try:
        parsed_service_date = date.fromisoformat(service_date)

        if parsed_service_date < timezone.localdate():
            raise ValueError("Past service dates are not allowed.")
        save_daily_menu(
            mess_id=mess_id,
            service_date=service_date,
            meals=meals,
            status=status,
        )
        request.session["daily_menu_message"] = (
            "Daily menu published successfully."
            if status == "PUBLISHED"
            else "Daily menu draft saved successfully."
        )
    except (ValueError, TypeError, PyMongoError):
        request.session["daily_menu_message"] = (
            "Unable to save the menu. Please check the date and menu items."
        )

    return redirect(f"/admin/meal-planning/?service_date={service_date}")


@admin_required
def admin_notifications_page(request):
    admin_user = request.admin_user

    if admin_user.get("role") not in {"MESS_OWNER", "STAFF"}:
        return redirect("dashboard")

    mess_id = admin_user.get("mess_id")

    if not mess_id:
        return render(request, "admin/notifications.html", {
            "admin_user": admin_user,
            "customers": [],
            "notification_message": "",
            "notification_error": "Your administrator account is not linked to a mess.",
        })

    notification_message = request.session.pop("notification_message", "")
    notification_error = ""

    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        message = request.POST.get("message", "").strip()
        notification_type = request.POST.get(
            "notification_type", "GENERAL"
        ).strip().upper()
        customer_id = request.POST.get("customer_id", "").strip() or None

        try:
            sent_count = send_notification(
                mess_id=mess_id,
                title=title,
                message=message,
                notification_type=notification_type,
                customer_id=customer_id,
            )

            request.session["notification_message"] = (
                f"Notification sent successfully to {sent_count} customer(s)."
            )
            return redirect("admin_notifications")

        except (ValueError, TypeError, PyMongoError):
            notification_error = (
                "Unable to send notification. Please check the entered information."
            )

    customers = []

    try:
        mess_object_id = (
            mess_id if isinstance(mess_id, ObjectId)
            else ObjectId(str(mess_id))
        )

        customer_records = db.users.find(
            {
                "mess_id": mess_object_id,
                "role": "CUSTOMER",
                "status": "ACTIVE",
            },
            {
                "_id": 1,
                "full_name": 1,
                "email": 1,
            },
        ).sort("full_name", 1)

        customers = [
            {
                "id": str(customer["_id"]),
                "full_name": customer.get("full_name", "Customer"),
                "email": customer.get("email", ""),
            }
            for customer in customer_records
        ]

    except (ValueError, TypeError, PyMongoError):
        notification_error = "Unable to load active customers."
        customers = []

    return render(
        request,
        "admin/notifications.html",
        {
            "admin_user": admin_user,
            "customers": customers,
            "notification_message": notification_message,
            "notification_error": notification_error,
        },
    )

