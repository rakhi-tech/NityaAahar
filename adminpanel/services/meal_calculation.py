from datetime import date, datetime

from bson import ObjectId
from bson.errors import InvalidId

from adminpanel.mongodb import db


def _to_object_id(value):
    if isinstance(value, ObjectId):
        return value

    try:
        return ObjectId(str(value))
    except (InvalidId, TypeError):
        return None


def _to_date(value):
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


def _is_customer_paused(mess_id, customer_id, service_date):
    """Check approved pause periods and approved resume dates."""

    pause_requests = db.pause_requests.find({
        "mess_id": mess_id,
        "customer_id": customer_id,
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

        if not (pause_start <= service_date <= pause_end):
            continue

        resume_requests = db.pause_requests.find({
            "mess_id": mess_id,
            "customer_id": customer_id,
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

            if (
                effective_date
                and pause_start <= effective_date <= service_date
                and effective_date <= pause_end
            ):
                resumed = True
                break

        if not resumed:
            return True

    return False


def get_daily_meal_counts(mess_id, service_date):
    """
    Calculate daily meal and service-method counts.

    Meal counts use active subscriptions and active plans.
    Pickup and delivery counts use valid saved preferences
    belonging to eligible subscribed customers.
    """

    mess_object_id = _to_object_id(mess_id)

    if mess_object_id is None:
        raise ValueError("Invalid mess ID.")

    if isinstance(service_date, str):
        try:
            service_date = date.fromisoformat(service_date)
        except ValueError:
            raise ValueError(
                "Service date must use YYYY-MM-DD format."
            )

    if isinstance(service_date, datetime):
        service_date = service_date.date()

    if not isinstance(service_date, date):
        raise ValueError("Invalid service date.")

    counts = {
        "BREAKFAST": 0,
        "LUNCH": 0,
        "DINNER": 0,
    }

    eligible_customers = {}

    subscriptions = db.subscriptions.find({
        "mess_id": mess_object_id,
        "status": "ACTIVE",
    })

    for subscription in subscriptions:
        start_date = _to_date(subscription.get("start_date"))
        end_date = _to_date(subscription.get("end_date"))

        if not start_date or not end_date:
            continue

        if not (start_date <= service_date <= end_date):
            continue

        customer_id = _to_object_id(
            subscription.get("customer_id")
        )
        plan_id = _to_object_id(
            subscription.get("plan_id")
        )

        if customer_id is None or plan_id is None:
            continue

        if _is_customer_paused(
            mess_object_id,
            customer_id,
            service_date,
        ):
            continue

        plan = db.plans.find_one({
            "_id": plan_id,
            "mess_id": mess_object_id,
            "status": "ACTIVE",
        })

        if not plan:
            continue

        meals = plan.get("meals_included", [])

        if not isinstance(meals, list):
            continue

        eligible_meals = set()

        for meal in meals:
            meal_name = str(meal).strip().upper()

            if meal_name in counts:
                counts[meal_name] += 1
                eligible_meals.add(meal_name)

        eligible_customers.setdefault(
            customer_id, set()
        ).update(eligible_meals)

    pickup_count = 0
    delivery_count = 0

    preferences = db.service_preferences.find({
        "mess_id": mess_object_id,
        "service_date": service_date.isoformat(),
    })

    for preference in preferences:
        customer_id = _to_object_id(
            preference.get("customer_id")
        )
        meal_type = str(
            preference.get("meal_type", "")
        ).strip().upper()
        service_method = str(
            preference.get("service_method", "")
        ).strip().upper()

        if customer_id not in eligible_customers:
            continue

        if meal_type not in eligible_customers[customer_id]:
            continue

        if service_method == "PICKUP":
            pickup_count += 1

        elif (
            service_method == "DELIVERY"
            and str(preference.get("delivery_address", "")).strip()
        ):
            delivery_count += 1

    return {
        "service_date": service_date.isoformat(),
        "mess_id": str(mess_object_id),
        "total_meals": sum(counts.values()),
        "meal_counts": counts,
        "pickup_count": pickup_count,
        "delivery_count": delivery_count,
    }
