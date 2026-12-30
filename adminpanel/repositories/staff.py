from datetime import datetime, timezone

from bson import ObjectId
from bson.errors import InvalidId
from pymongo.errors import DuplicateKeyError

from adminpanel.mongodb import db


users_collection = db.users


def _to_object_id(value):
    """Convert a valid value to MongoDB ObjectId."""
    if isinstance(value, ObjectId):
        return value

    try:
        return ObjectId(str(value))
    except (InvalidId, TypeError):
        return None


def get_staff_list(mess_id):
    """Return staff accounts belonging to one authorized mess."""
    mess_object_id = _to_object_id(mess_id)

    if mess_object_id is None:
        return []

    staff_list = list(
        users_collection.find(
            {
                "mess_id": mess_object_id,
                "role": "STAFF",
            },
            {
                "password": 0,
            },
        ).sort("created_at", -1)
    )

    for staff in staff_list:
        staff["id"] = str(staff.pop("_id"))

    return staff_list


def create_staff(
    full_name,
    email,
    phone,
    password_hash,
    mess_id,
    created_by,
):
    """Create a staff account inside the owner's mess."""
    mess_object_id = _to_object_id(mess_id)
    creator_id = _to_object_id(created_by)

    if mess_object_id is None or creator_id is None:
        return False, "Invalid mess or owner account."

    full_name = full_name.strip() if isinstance(full_name, str) else ""
    email = email.strip().lower() if isinstance(email, str) else ""
    phone = phone.strip() if isinstance(phone, str) else ""

    if not full_name or not email or not password_hash:
        return False, "Name, email and password are required."

    if len(full_name) > 100:
        return False, "Name cannot exceed 100 characters."

    if len(email) > 254:
        return False, "Email cannot exceed 254 characters."

    if len(phone) > 20:
        return False, "Phone cannot exceed 20 characters."

    if not isinstance(password_hash, str) or len(password_hash) < 20:
        return False, "Invalid password hash."

    existing = users_collection.find_one({"email": email})

    if existing:
        return False, "An account with this email already exists."

    staff_document = {
        "full_name": full_name,
        "email": email,
        "phone": phone,
        "password": password_hash,
        "role": "STAFF",
        "mess_id": mess_object_id,
        "status": "ACTIVE",
        "created_by": creator_id,
        "created_at": datetime.now(timezone.utc),
    }

    try:
        result = users_collection.insert_one(staff_document)
        return True, str(result.inserted_id)

    except DuplicateKeyError:
        return False, "An account with this email already exists."


def update_staff_status(staff_id, mess_id, status):
    """Activate or deactivate a staff account within one mess."""
    staff_object_id = _to_object_id(staff_id)
    mess_object_id = _to_object_id(mess_id)

    if staff_object_id is None or mess_object_id is None:
        return False, "Invalid staff or mess ID."

    if status not in {"ACTIVE", "INACTIVE"}:
        return False, "Invalid account status."

    result = users_collection.update_one(
        {
            "_id": staff_object_id,
            "mess_id": mess_object_id,
            "role": "STAFF",
        },
        {
            "$set": {
                "status": status,
                "updated_at": datetime.now(timezone.utc),
            }
        },
    )

    if result.matched_count == 0:
        return False, "Staff account not found in your mess."

    return True, "Staff account status updated successfully."
