from django.contrib.auth.hashers import check_password
from adminpanel.mongodb import db


users_collection = db["users"]


def authenticate_customer(email, password):
    """Authenticate an active customer using their MongoDB account."""

    if not isinstance(email, str) or not isinstance(password, str):
        return None

    email = email.strip().lower()

    if not email or not password:
        return None

    user = users_collection.find_one({
        "email": email,
        "role": "CUSTOMER",
        "status": "ACTIVE",
    })

    if not user:
        return None

    stored_password = user.get("password")

    if not isinstance(stored_password, str):
        return None

    try:
        if not check_password(password, stored_password):
            return None
    except (ValueError, TypeError):
        return None

    mess_id = user.get("mess_id")

    if not mess_id:
        return None

    return {
        "user_id": str(user["_id"]),
        "full_name": user.get("full_name", ""),
        "email": user.get("email", ""),
        "mess_id": str(mess_id),
        "role": "CUSTOMER",
    }

from bson import ObjectId
from bson.errors import InvalidId


def get_current_customer(customer_id):
    """Fetch and validate the currently logged-in customer."""

    if not isinstance(customer_id, str) or not customer_id:
        return None

    try:
        object_id = ObjectId(customer_id)
    except (InvalidId, TypeError):
        return None

    customer = users_collection.find_one({
        "_id": object_id,
        "role": "CUSTOMER",
        "status": "ACTIVE",
    })

    if not customer or not customer.get("mess_id"):
        return None

    return {
        "user_id": str(customer["_id"]),
        "full_name": customer.get("full_name", ""),
        "email": customer.get("email", ""),
        "mess_id": str(customer["mess_id"]),
        "role": "CUSTOMER",
        "status": customer.get("status", ""),
    }
