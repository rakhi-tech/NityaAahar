from datetime import date, datetime, time

from bson import ObjectId
from pymongo.errors import DuplicateKeyError

from django.utils import timezone

from adminpanel.mongodb import db
from userpanel.repositories.preferences import (
    get_active_subscription,
    has_approved_pause,
)


preferences_collection = db["service_preferences"]
tiffin_records_collection = db["tiffin_records"]


def _parse_service_date(value):
    """Convert supported service-date values to Python date."""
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


def generate_tiffin_records(mess_id, service_date):
    """
    Generate tiffin records only for saved customer meal preferences.

    Existing records are never overwritten. The MongoDB unique index
    protects against duplicate records for the same customer, mess,
    service date and meal type.
    """
    if not isinstance(mess_id, ObjectId):
        try:
            mess_id = ObjectId(str(mess_id))
        except (TypeError, ValueError):
            raise ValueError("Invalid mess ID.")

    service_date = _parse_service_date(service_date)

    if service_date is None:
        raise ValueError("Invalid service date.")

    service_date_text = service_date.isoformat()
    now = timezone.now()

    preferences = preferences_collection.find({
        "mess_id": mess_id,
        "service_date": service_date_text,
    })

    result = {
        "service_date": service_date_text,
        "total_preferences": 0,
        "created": 0,
        "skipped": 0,
        "invalid": 0,
        "errors": [],
    }

    for preference in preferences:
        result["total_preferences"] += 1

        customer_id = preference.get("customer_id")
        meal_type = str(
            preference.get("meal_type", "")
        ).strip().upper()

        service_method = str(
            preference.get("service_method", "")
        ).strip().upper()

        delivery_address = str(
            preference.get("delivery_address", "")
        ).strip()

        if (
            not isinstance(customer_id, ObjectId)
            or meal_type not in {"BREAKFAST", "LUNCH", "DINNER"}
            or service_method not in {"PICKUP", "DELIVERY"}
        ):
            result["invalid"] += 1
            continue

        if service_method == "DELIVERY" and not delivery_address:
            result["invalid"] += 1
            continue

        if service_method == "PICKUP":
            delivery_address = ""

        subscription_data = get_active_subscription(
            customer_id,
            mess_id,
            service_date,
        )

        if not subscription_data:
            result["invalid"] += 1
            continue

        plan_meals = subscription_data["plan"].get(
            "meals_included", []
        )

        if meal_type not in plan_meals:
            result["invalid"] += 1
            continue

        if has_approved_pause(
            customer_id,
            mess_id,
            service_date,
        ):
            result["skipped"] += 1
            continue

        record = {
            "customer_id": customer_id,
            "mess_id": mess_id,
            "service_date": service_date_text,
            "meal_type": meal_type,
            "service_method": service_method,
            "delivery_address": delivery_address,
            "tiffin_status": "PENDING",
            "delivery_status": (
                "PENDING"
                if service_method == "DELIVERY"
                else "NOT_REQUIRED"
            ),
            "created_at": now,
            "updated_at": now,
            "demo_record": False,
        }

        try:
            tiffin_records_collection.insert_one(record)
            result["created"] += 1

        except DuplicateKeyError:
            result["skipped"] += 1

    return result
