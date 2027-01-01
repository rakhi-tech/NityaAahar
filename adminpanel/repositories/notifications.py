from datetime import datetime, timezone

from bson import ObjectId
from bson.errors import InvalidId

from adminpanel.mongodb import db


def send_notification(mess_id, title, message, notification_type, customer_id=None):
    try:
        mess_object_id = ObjectId(str(mess_id))
    except (InvalidId, TypeError):
        raise ValueError("Invalid mess ID.")

    title = str(title).strip()
    message = str(message).strip()
    notification_type = str(notification_type).strip().upper()

    if not title or len(title) > 120:
        raise ValueError("Title must contain 1 to 120 characters.")

    if not message or len(message) > 1000:
        raise ValueError("Message must contain 1 to 1000 characters.")

    if notification_type not in {"GENERAL", "BILLING", "MEAL", "SERVICE"}:
        raise ValueError("Invalid notification type.")

    customer_query = {
        "mess_id": mess_object_id,
        "role": "CUSTOMER",
        "status": "ACTIVE",
    }

    if customer_id:
        try:
            customer_query["_id"] = ObjectId(str(customer_id))
        except (InvalidId, TypeError):
            raise ValueError("Invalid customer ID.")

    customers = list(db.users.find(customer_query, {"_id": 1}))

    if not customers:
        raise ValueError("No eligible customers found.")

    created_at = datetime.now(timezone.utc)

    records = [
        {
            "customer_id": customer["_id"],
            "mess_id": mess_object_id,
            "title": title,
            "message": message,
            "notification_type": notification_type,
            "is_read": False,
            "created_at": created_at,
        }
        for customer in customers
    ]

    result = db.notifications.insert_many(records)
    return len(result.inserted_ids)
