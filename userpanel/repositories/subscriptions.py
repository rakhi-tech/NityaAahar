from datetime import datetime, time

from userpanel.repositories.preferences import (
    subscriptions_collection,
    plans_collection,
)


def get_customer_active_subscription(customer_id, mess_id):
    """Return the active subscription and its plan for this customer."""

    subscription = subscriptions_collection.find_one({
        "customer_id": customer_id,
        "mess_id": mess_id,
        "status": "ACTIVE",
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

    start_date = subscription.get("start_date")
    end_date = subscription.get("end_date")

    def format_date(value):
        if isinstance(value, datetime):
            return value.strftime("%d %b %Y")
        if isinstance(value, str):
            return value
        return "Not available"

    return {
        "plan_name": plan.get("plan_name", "Not available"),
        "price": plan.get("price", 0),
        "duration_days": plan.get("duration_days", 0),
        "meals_included": plan.get("meals_included", []),
        "start_date": format_date(start_date),
        "end_date": format_date(end_date),
        "status": subscription.get("status", ""),
    }
