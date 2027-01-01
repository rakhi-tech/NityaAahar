
import re
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from django.shortcuts import render, redirect
from django.utils import timezone
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.contrib.auth.hashers import make_password, check_password

from pymongo.errors import DuplicateKeyError, PyMongoError

from user_portal.decorators import customer_login_required
from adminpanel.auth_utils import authenticate_admin, start_admin_session

from database.user_repository import (
    find_customer_subscription,
    find_active_mess,
    find_user_by_email,
    find_user_by_id,
    find_mess_by_id,
    create_customer,
    find_published_daily_menu,
    update_customer_profile,
    find_active_customer_subscription,
    create_pause_request,
    create_resume_request,
    find_customer_pause_requests,
    save_service_preference,
    find_customer_service_preferences,
    find_customer_bills,
    find_customer_payments,
    find_customer_credit_transactions,
    find_customer_notifications,
    find_customer_tiffin_records,
)


def home(request):
    """Display the public NityaAahar landing page."""
    return render(request, "user/home.html")


def register_page(request):
    """Register a new customer and save the account in MongoDB."""

    errors = []
    form_data = {}
    success_message = ""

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
        elif len(full_name) > 100:
            errors.append("Full name cannot exceed 100 characters.")

        cleaned_phone = re.sub(r"[\s-]", "", phone)

        if not re.fullmatch(r"(?:\+91)?[6-9][0-9]{9}", cleaned_phone):
            errors.append(
                "Please enter a valid 10-digit Indian mobile number."
            )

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

        if not errors:
            try:
                mess = find_active_mess(mess_code)

                if not mess:
                    errors.append(
                        "Invalid mess code or the mess is not active."
                    )
                else:
                    existing_user = find_user_by_email(email)

                    if existing_user:
                        errors.append(
                            "An account with this email already exists."
                        )
                    else:
                        password_hash = make_password(password)

                        create_customer(
                            full_name=full_name,
                            email=email,
                            phone=cleaned_phone,
                            password_hash=password_hash,
                            mess_id=mess["_id"],
                        )

                        success_message = (
                            "Your account has been created successfully. "
                            "You can now log in."
                        )

            except DuplicateKeyError:
                errors.append(
                    "An account with this email already exists."
                )

            except (PyMongoError, RuntimeError):
                errors.append(
                    "Unable to connect to the registration database. "
                    "Please try again later."
                )

    return render(
        request,
        "user/register.html",
        {
            "errors": errors,
            "form_data": form_data,
            "success_message": success_message,
        }
    )


def login_page(request):
    """Authenticate customers and admin roles through one login page."""

    errors = []

    if request.session.get("admin_user_id"):
        return redirect("/admin/")

    if request.session.get("user_id"):
        return redirect("/user/dashboard/")

    if request.method == "POST":
        email = request.POST.get("email", "").strip().lower()
        password = request.POST.get("password", "")

        if not email or not password:
            errors.append("Please enter your email and password.")
        else:
            try:
                # First check whether this is an authorized admin account.
                admin_data = authenticate_admin(email, password)

                if admin_data:
                    start_admin_session(request, admin_data)
                    return redirect("/admin/")

                # If not an admin, check customer credentials.
                customer = find_user_by_email(email)

                if customer is None:
                    errors.append("Invalid email or password.")
                elif customer.get("role") != "CUSTOMER":
                    errors.append("Invalid email or password.")
                elif customer.get("status") != "ACTIVE":
                    errors.append(
                        "Your account is inactive. Please contact your mess."
                    )
                elif not check_password(
                    password,
                    customer.get("password", "")
                ):
                    errors.append("Invalid email or password.")
                else:
                    request.session.flush()
                    request.session["user_id"] = str(customer["_id"])
                    request.session.set_expiry(3600)
                    return redirect("/user/dashboard/")

            except (PyMongoError, RuntimeError):
                errors.append(
                    "Unable to connect to the account service. "
                    "Please try again later."
                )

    return render(request, "user/login.html", {"errors": errors})


def logout_page(request):
    """Log out the customer by clearing the session."""
    request.session.flush()
    return redirect("/login/")


@customer_login_required
def dashboard_page(request):
    """Display the logged-in customer's real dashboard data."""
    customer = request.customer

    context = {
        "customer": customer,
        "meal_plan": None,
        "plan_error": "",
        "pending_balance": 0,
        "tiffin_status": "No Records",
        "latest_tiffin": None,
    }

    try:
        context["meal_plan"] = find_customer_subscription(
            customer_id=customer["_id"],
            mess_id=customer["mess_id"],
        )

        local_today = datetime.now(
            ZoneInfo("Asia/Kolkata")
        ).date().isoformat()

        context["selected_date"] = local_today
        context["daily_menu"] = find_published_daily_menu(
            mess_id=customer["mess_id"],
            service_date=local_today,
        )

        bills = find_customer_bills(
            customer_id=customer["_id"],
            mess_id=customer["mess_id"],
        )

        context["pending_balance"] = round(
            sum(
                float(bill.get("pending_amount", max(
                    float(bill.get("amount", 0)) -
                    float(bill.get("paid_amount", 0)), 0
                )))
                for bill in bills
            ),
            2
        )

        tiffin_records = find_customer_tiffin_records(
            customer_id=customer["_id"],
            mess_id=customer["mess_id"],
        )

        if tiffin_records:
            context["latest_tiffin"] = tiffin_records[0]
            context["tiffin_status"] = (
                tiffin_records[0].get("tiffin_status", "PENDING")
            )

    except (PyMongoError, RuntimeError, TypeError, ValueError) as error:
        print("Dashboard data error:", error)
        context["plan_error"] = (
            "Some dashboard information could not be loaded."
        )

    return render(request, "user/dashboard.html", context)


@customer_login_required
def profile_page(request):
    """Display the customer's personal and mess details."""
    customer = request.customer

    try:
        mess = find_mess_by_id(customer.get("mess_id"))
    except (PyMongoError, RuntimeError):
        mess = None

    return render(
        request,
        "user/profile.html",
        {
            "customer": customer,
            "mess": mess,
        }
    )


@customer_login_required
def edit_profile_page(request):
    """Allow the customer to update their name and phone."""

    customer = request.customer
    errors = []
    success_message = ""

    form_data = {
        "full_name": customer.get("full_name", ""),
        "email": customer.get("email", ""),
        "phone": customer.get("phone", ""),
    }

    if request.method == "POST":
        full_name = request.POST.get("full_name", "").strip()
        phone = request.POST.get("phone", "").strip()

        form_data["full_name"] = full_name
        form_data["phone"] = phone

        if not full_name:
            errors.append("Please enter your full name.")
        elif len(full_name) > 100:
            errors.append("Full name cannot exceed 100 characters.")

        cleaned_phone = re.sub(r"[\s-]", "", phone)

        if not re.fullmatch(r"(?:\+91)?[6-9][0-9]{9}", cleaned_phone):
            errors.append(
                "Please enter a valid 10-digit Indian mobile number."
            )

        if not errors:
            try:
                updated = update_customer_profile(
                    user_id=customer["_id"],
                    mess_id=customer["mess_id"],
                    full_name=full_name,
                    phone=cleaned_phone,
                )

                if updated:
                    success_message = (
                        "Your profile has been updated successfully."
                    )
                    form_data["phone"] = cleaned_phone
                else:
                    errors.append(
                        "Your profile could not be updated. "
                        "Please log in again."
                    )

            except (PyMongoError, RuntimeError):
                errors.append(
                    "Unable to save your profile. Please try again later."
                )

    return render(
        request,
        "user/edit_profile.html",
        {
            "errors": errors,
            "success_message": success_message,
            "form_data": form_data,
        }
    )


@customer_login_required
def meal_plan_page(request):
    """Display the customer's active or upcoming assigned meal plan."""
    customer = request.customer
    context = {"meal_plan": None, "plan_error": ""}

    try:
        context["meal_plan"] = find_customer_subscription(
            customer_id=customer["_id"],
            mess_id=customer["mess_id"],
        )
    except (PyMongoError, RuntimeError):
        context["plan_error"] = "Unable to load your meal plan. Please try again."

    return render(request, "user/meal_plan.html", context)


@customer_login_required
def daily_meals_page(request):
    """Display the published daily menu for the selected service date."""

    customer = request.customer
    today = timezone.localdate()
    selected_date = request.GET.get("service_date", today.isoformat())

    context = {
        "selected_date": selected_date,
        "today_date": today.isoformat(),
        "daily_menu": None,
        "menu_error": "",
    }

    try:
        parsed_date = date.fromisoformat(selected_date)
        if parsed_date < today:
            raise ValueError("Past dates cannot be selected.")
        daily_menu = find_published_daily_menu(
            mess_id=customer.get("mess_id"),
            service_date=parsed_date.isoformat(),
        )
        context["selected_date"] = parsed_date.isoformat()
        context["daily_menu"] = daily_menu

    except ValueError:
        context["menu_error"] = "Please select today or a future service date."
    except (PyMongoError, RuntimeError):
        context["menu_error"] = (
            "Unable to load the daily menu. Please try again later."
        )

    return render(request, "user/daily_meals.html", context)


@customer_login_required
def pause_resume_page(request):
    """Display and save customer pause and resume requests."""

    customer = request.customer

    local_timezone = ZoneInfo("Asia/Kolkata")
    current_time = datetime.now(local_timezone)
    today = current_time.date()

    context = {
        "success_message": "",
        "error_message": "",
        "pause_requests": [],
        "today": today.isoformat(),
    }

    try:
        mess = find_mess_by_id(customer.get("mess_id"))

        if mess is None or mess.get("status") != "ACTIVE":
            context["error_message"] = (
                "Your assigned mess is unavailable. "
                "Please contact support."
            )

        elif request.method == "POST":
            request_type = request.POST.get(
                "request_type", ""
            ).strip()

            if request_type == "PAUSE":
                start_date_text = request.POST.get(
                    "pause_start", ""
                ).strip()

                end_date_text = request.POST.get(
                    "pause_end", ""
                ).strip()

                reason = request.POST.get(
                    "pause_reason", ""
                ).strip()

                try:
                    start_date = date.fromisoformat(start_date_text)
                    end_date = date.fromisoformat(end_date_text)

                    if start_date <= today:
                        context["error_message"] = (
                            "Pause must start from a future date."
                        )
                    elif end_date < start_date:
                        context["error_message"] = (
                            "Pause end date cannot be before start date."
                        )
                    elif not reason:
                        context["error_message"] = (
                            "Please enter a reason for the pause."
                        )
                    else:
                        cutoff_text = mess.get(
                            "pause_cutoff_time", ""
                        )

                        try:
                            cutoff_time = time.fromisoformat(cutoff_text)
                        except (ValueError, TypeError):
                            cutoff_time = None

                        if cutoff_time is None:
                            context["error_message"] = (
                                "The mess pause cutoff is not configured "
                                "correctly. Please contact the mess owner."
                            )
                        else:
                            deadline_date = (
                                start_date - timedelta(days=1)
                            )

                            deadline = datetime.combine(
                                deadline_date,
                                cutoff_time,
                                tzinfo=local_timezone
                            )

                            if current_time >= deadline:
                                context["error_message"] = (
                                    "This pause request is too late. "
                                    "Please contact your mess owner."
                                )
                            else:
                                request_id = create_pause_request(
                                    customer_id=customer["_id"],
                                    mess_id=customer["mess_id"],
                                    start_date=start_date.isoformat(),
                                    end_date=end_date.isoformat(),
                                    reason=reason,
                                )

                                if request_id:
                                    context["success_message"] = (
                                        "Your pause request has been "
                                        "submitted successfully. "
                                        "It is awaiting owner approval."
                                    )
                                else:
                                    context["error_message"] = (
                                        "Your pause request could not be saved."
                                    )

                except ValueError:
                    context["error_message"] = (
                        "Please enter valid pause dates."
                    )

            elif request_type == "RESUME":
                resume_date_text = request.POST.get(
                    "resume_date", ""
                ).strip()

                try:
                    resume_date = date.fromisoformat(resume_date_text)

                    if resume_date < today:
                        context["error_message"] = (
                            "Resume date cannot be in the past."
                        )
                    else:
                        request_id = create_resume_request(
                            customer_id=customer["_id"],
                            mess_id=customer["mess_id"],
                            effective_date=resume_date.isoformat(),
                        )

                        if request_id:
                            context["success_message"] = (
                                "Your resume request has been "
                                "submitted successfully. "
                                "It is awaiting owner approval."
                            )
                        else:
                            context["error_message"] = (
                                "Your resume request could not be saved."
                            )

                except ValueError:
                    context["error_message"] = (
                        "Please enter a valid resume date."
                    )

            else:
                context["error_message"] = "Invalid request type."

        context["pause_requests"] = find_customer_pause_requests(
            customer_id=customer["_id"],
            mess_id=customer["mess_id"],
        )

    except (PyMongoError, RuntimeError) as error:
        print("Pause/resume database error:", error)

        context["error_message"] = (
            "Unable to process your request right now. "
            "Please try again later."
        )

    return render(
        request,
        "user/pause_resume.html",
        context
    )


@customer_login_required
def pickup_delivery_page(request):
    """
    Save and display the customer's pickup/delivery preferences.
    """

    customer = request.customer

    local_timezone = ZoneInfo("Asia/Kolkata")
    today = datetime.now(local_timezone).date()

    context = {
        "today": today.isoformat(),
        "success_message": "",
        "error_message": "",
        "preferences": [],
    }

    try:
        # Get the customer's active subscription.
        subscription_data = find_active_customer_subscription(
            customer_id=customer["_id"],
            mess_id=customer["mess_id"],
        )

        if request.method == "POST":

            meal_type = request.POST.get(
                "meal_type", ""
            ).strip()

            service_date_text = request.POST.get(
                "service_date", ""
            ).strip()

            service_method = request.POST.get(
                "service_method", ""
            ).strip()

            delivery_address = request.POST.get(
                "delivery_address", ""
            ).strip()

            allowed_meals = ["BREAKFAST", "LUNCH", "DINNER"]
            allowed_methods = ["PICKUP", "DELIVERY"]

            # Check that the meal selection is valid.
            if meal_type not in allowed_meals:
                context["error_message"] = (
                    "Please select a valid meal."
                )

            elif service_method not in allowed_methods:
                context["error_message"] = (
                    "Please select pickup or delivery."
                )

            elif subscription_data is None:
                context["error_message"] = (
                    "You do not have an active meal subscription. "
                    "Please contact your mess."
                )

            else:
                plan = subscription_data.get("plan", {})
                subscription = subscription_data.get(
                    "subscription", {}
                )

                included_meals = plan.get("meals_included", [])

                if meal_type not in included_meals:
                    context["error_message"] = (
                        "This meal is not included in your current plan."
                    )
                else:
                    try:
                        selected_date = date.fromisoformat(
                            service_date_text
                        )

                        if selected_date < today:
                            context["error_message"] = (
                                "Service date cannot be in the past."
                            )

                        elif service_method == "DELIVERY" and not delivery_address:
                            context["error_message"] = (
                                "Please enter your delivery address."
                            )

                        else:
                            # Check the selected date against
                            # the subscription start and end dates.
                            start_value = subscription.get("start_date")
                            end_value = subscription.get("end_date")

                            if (
                                not isinstance(start_value, datetime)
                                or not isinstance(end_value, datetime)
                            ):
                                context["error_message"] = (
                                    "Your subscription dates are unavailable. "
                                    "Please contact your mess."
                                )
                            elif not (
                                start_value.date()
                                <= selected_date
                                <= end_value.date()
                            ):
                                context["error_message"] = (
                                    "The selected date is outside your "
                                    "subscription period."
                                )
                            else:
                                # Pickup does not need a delivery address.
                                if service_method == "PICKUP":
                                    delivery_address = ""

                                saved = save_service_preference(
                                    customer_id=customer["_id"],
                                    mess_id=customer["mess_id"],
                                    service_date=selected_date.isoformat(),
                                    meal_type=meal_type,
                                    service_method=service_method,
                                    delivery_address=delivery_address,
                                )

                                if saved:
                                    context["success_message"] = (
                                        "Your pickup/delivery preference "
                                        "has been saved successfully."
                                    )
                                else:
                                    context["error_message"] = (
                                        "Your preference could not be saved. "
                                        "Please try again."
                                    )

                    except ValueError:
                        context["error_message"] = (
                            "Please enter a valid service date."
                        )

        # Load saved preferences for this customer and mess.
        context["preferences"] = find_customer_service_preferences(
            customer_id=customer["_id"],
            mess_id=customer["mess_id"],
        )

    except DuplicateKeyError:
        context["error_message"] = (
            "This preference already exists. Please refresh the page "
            "and try again."
        )

    except (PyMongoError, RuntimeError) as error:
        print("Pickup/delivery database error:", error)

        context["error_message"] = (
            "Unable to process your preference right now. "
            "Please try again later."
        )

    return render(
        request,
        "user/pickup_delivery.html",
        context
    )


@customer_login_required
def tiffin_status_page(request):
    """
    Display the logged-in customer's tiffin status.
    """

    customer = request.customer

    tiffin_records = []
    tiffin_error = ""

    try:
        tiffin_records = find_customer_tiffin_records(
            customer_id=customer["_id"],
            mess_id=customer["mess_id"]
        )

    except (PyMongoError, RuntimeError, TypeError, ValueError):
        tiffin_error = (
            "Unable to load tiffin status. Please try again later."
        )

    return render(
        request,
        "user/tiffin_status.html",
        {
            "tiffin_records": tiffin_records,
            "tiffin_error": tiffin_error,
        }
    )

@customer_login_required
def bills_payments_page(request):
    """
    Display the logged-in customer's bills and payment history.

    Each customer can see only their own records.
    """

    # Get the logged-in customer.
    customer = request.customer

    # Prepare empty values for the page.
    context = {
        "bills": [],
        "payments": [],
        "bills_error": "",
        "total_billed": 0,
        "total_paid": 0,
        "total_pending": 0,
    }

    try:
        # Fetch only this customer's bills.
        bills = find_customer_bills(
            customer_id=customer["_id"],
            mess_id=customer["mess_id"],
        )

        # Fetch only this customer's payments.
        payments = find_customer_payments(
            customer_id=customer["_id"],
            mess_id=customer["mess_id"],
        )

        # Store the IDs of this customer's bills.
        customer_bill_ids = {
            str(bill["_id"]) for bill in bills
        }

        # Calculate successful payments for each bill.
        successful_payments = {}

        for payment in payments:

            if payment.get("status") == "SUCCESS":

                bill_id = str(payment.get("bill_id"))

                # Count only payments linked to this customer's bills.
                if bill_id in customer_bill_ids:

                    amount = payment.get("amount", 0)

                    successful_payments[bill_id] = (
                        successful_payments.get(bill_id, 0) + amount
                    )

                    context["total_paid"] += amount

        # Calculate bill totals and pending balances.
        for bill in bills:

            bill_id = str(bill["_id"])

            total_amount = bill.get("total_amount", 0)

            paid_amount = successful_payments.get(bill_id, 0)

            pending_amount = max(total_amount - paid_amount, 0)

            bill["paid_amount"] = paid_amount
            bill["pending_amount"] = pending_amount

            context["total_billed"] += total_amount
            context["total_pending"] += pending_amount

        # Send the records to the HTML page.
        context["bills"] = bills
        context["payments"] = payments

    except (PyMongoError, RuntimeError, TypeError, ValueError) as error:

        print("Bills and payments database error:", error)

        context["bills_error"] = (
            "Unable to load your bills and payment history. "
            "Please try again later."
        )

    return render(
        request,
        "user/bills_payments.html",
        context
    )
@customer_login_required
def credits_page(request):
    """
    Display the logged-in customer's credit balance
    and credit transaction history.
    """

    # Get the logged-in customer.
    customer = request.customer

    # Prepare the page values.
    context = {
        "credit_transactions": [],
        "credit_balance": 0,
        "credits_error": "",
    }

    try:
        # Fetch only this customer's credit transactions.
        transactions = find_customer_credit_transactions(
            customer_id=customer["_id"],
            mess_id=customer["mess_id"],
        )

        # Use the authoritative balance maintained in users collection.
        credit_balance = float(customer.get("credit_balance", 0) or 0)

        # Send the values to the HTML page.
        context["credit_transactions"] = transactions
        context["credit_balance"] = round(credit_balance, 2)

    except (PyMongoError, RuntimeError, TypeError, ValueError) as error:

        print("Credits database error:", error)

        context["credits_error"] = (
            "Unable to load your credit details. "
            "Please try again later."
        )

    return render(
        request,
        "user/credits.html",
        context
    )

@customer_login_required
def notifications_page(request):
    """
    Display notifications belonging to the logged-in customer.
    """

    # Get the logged-in customer.
    customer = request.customer

    # Prepare the page values.
    context = {
        "notifications": [],
        "unread_count": 0,
        "notifications_error": "",
    }

    try:
        # Fetch only this customer's notifications.
        notifications = find_customer_notifications(
            customer_id=customer["_id"],
            mess_id=customer["mess_id"],
        )

        # Count unread notifications.
        unread_count = 0

        for notification in notifications:
            if not notification.get("is_read", False):
                unread_count += 1

        # Add database results to the page.
        context["notifications"] = notifications
        context["unread_count"] = unread_count

    except (RuntimeError, TypeError, ValueError) as error:
        print("Notifications loading error:", error)
        context["notifications_error"] = (
            "Unable to load notifications. Please try again."
        )

    return render(
        request,
        "user/notifications.html",
        context
    )