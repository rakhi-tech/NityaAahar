from datetime import date, datetime, time

from django.utils import timezone

from adminpanel.mongodb import db


preferences_collection = db["service_preferences"]
subscriptions_collection = db["subscriptions"]
plans_collection = db["plans"]
pause_requests_collection = db["pause_requests"]


def _to_date(value):
    """Convert supported MongoDB date values into Python date."""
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


def get_active_subscription(customer_id, mess_id, service_date):
    """Return the customer's active subscription and its plan for a service date."""
    service_date_start = datetime.combine(service_date, time.min)
    service_date_end = datetime.combine(service_date, time.max)

    subscription = subscriptions_collection.find_one({
        "customer_id": customer_id,
        "mess_id": mess_id,
        "status": "ACTIVE",
        "start_date": {"$lte": service_date_end},
        "end_date": {"$gte": service_date_start},
    })

    if not subscription:
        return None

    plan = plans_collection.find_one({
        "_id": subscription.get("plan_id"),
        "mess_id": mess_id,
        "status": "ACTIVE",
    })

    if not plan:
        return None

    return {
        "subscription": subscription,
        "plan": plan,
    }


def has_approved_pause(customer_id, mess_id, service_date):
    """
    Check whether an approved pause is active on the service date.

    An approved resume ends the pause from its effective date.
    Pending and rejected resume requests do not end a pause.
    """
    service_date = _to_date(service_date)

    if not service_date:
        return False

    pause_requests = pause_requests_collection.find({
        "customer_id": customer_id,
        "mess_id": mess_id,
        "$or": [
            {"request_type": "PAUSE"},
            {"type": "PAUSE"},
        ],
        "status": "APPROVED",
    })

    for pause_request in pause_requests:
        pause_start = _to_date(pause_request.get("start_date"))
        pause_end = _to_date(pause_request.get("end_date"))

        if not pause_start or not pause_end:
            continue

        if pause_start > pause_end:
            continue

        if not (pause_start <= service_date <= pause_end):
            continue

        resume_requests = pause_requests_collection.find({
            "customer_id": customer_id,
            "mess_id": mess_id,
            "$or": [
                {"request_type": "RESUME"},
                {"type": "RESUME"},
            ],
            "status": "APPROVED",
        })

        resumed = False

        for resume_request in resume_requests:
            effective_date = _to_date(
                resume_request.get("effective_date")
            )

            if not effective_date:
                continue

            if pause_start <= effective_date <= pause_end:
                if effective_date <= service_date:
                    resumed = True
                    break

        if not resumed:
            return True

    return False


def validate_customer_meal(customer_id, mess_id, service_date, meal_type):
    """Validate subscription, plan meal and approved pause."""
    allowed_meals = {"BREAKFAST", "LUNCH", "DINNER"}

    if meal_type not in allowed_meals:
        return False, "Invalid meal type."

    subscription_data = get_active_subscription(
        customer_id,
        mess_id,
        service_date,
    )

    if not subscription_data:
        return False, "No active subscription for this date."

    plan_meals = subscription_data["plan"].get("meals_included", [])

    if meal_type not in plan_meals:
        return False, "This meal is not included in your plan."

    if has_approved_pause(customer_id, mess_id, service_date):
        return False, "Service is paused for this date."

    return True, "Meal preference is valid."


def save_service_preference(
    customer_id,
    mess_id,
    service_date,
    meal_type,
    service_method,
    delivery_address="",
):
    """Validate and save one customer meal preference."""
    if service_method not in {"PICKUP", "DELIVERY"}:
        return False, "Invalid service method."

    is_valid, message = validate_customer_meal(
        customer_id,
        mess_id,
        service_date,
        meal_type,
    )

    if not is_valid:
        return False, message

    if service_method == "DELIVERY" and not delivery_address.strip():
        return False, "Delivery address is required."

    if service_method == "PICKUP":
        delivery_address = ""

    service_date_text = service_date.strftime("%Y-%m-%d")
    now = timezone.now()

    preferences_collection.update_one(
        {
            "customer_id": customer_id,
            "mess_id": mess_id,
            "service_date": service_date_text,
            "meal_type": meal_type,
        },
        {
            "$set": {
                "service_method": service_method,
                "delivery_address": delivery_address,
                "updated_at": now,
            },
            "$setOnInsert": {
                "created_at": now,
            },
        },
        upsert=True,
    )

    return True, "Meal preference saved successfully."
