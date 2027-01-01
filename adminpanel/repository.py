
"""
Read-only MongoDB repository for the NityaAahar Admin portal.

Every mess-scoped function requires an authorized mess_id.
This module does not perform authentication or grant permissions.
Callers must verify the user's role and mess ownership first.
"""

from bson import ObjectId
from bson.errors import InvalidId

from adminpanel.mongodb import db


def _to_object_id(value):
    """Convert a valid ID to ObjectId; return None for invalid IDs."""
    if isinstance(value, ObjectId):
        return value

    try:
        return ObjectId(str(value))
    except (InvalidId, TypeError):
        return None


def get_mess_summary(mess_id):
    """Return one mess record using its authorized ID."""
    mess_object_id = _to_object_id(mess_id)

    if mess_object_id is None:
        return None

    return db.messes.find_one({"_id": mess_object_id})


def get_dashboard_counts(mess_id):
    """Return dashboard counts limited to one mess."""
    mess_object_id = _to_object_id(mess_id)

    if mess_object_id is None:
        return None

    scope = {"mess_id": mess_object_id}

    return {
        "customers": db.users.count_documents({
            **scope,
            "role": "CUSTOMER"
        }),
        "staff": db.users.count_documents({
            **scope,
            "role": "STAFF"
        }),
        "active_subscriptions": db.subscriptions.count_documents({
            **scope,
            "status": "ACTIVE"
        }),
        "pending_pause_requests": db.pause_requests.count_documents({
            **scope,
            "status": "PENDING"
        }),
        "plans": db.plans.count_documents(scope),
        "bills": db.bills.count_documents(scope),
        "payments": db.payments.count_documents(scope),
    }


def get_customers(mess_id, limit=50, skip=0):
    """Return paginated customer records for one mess."""
    mess_object_id = _to_object_id(mess_id)

    if mess_object_id is None:
        return []

    limit = max(1, min(int(limit), 100))
    skip = max(0, int(skip))

    cursor = db.users.find(
        {
            "mess_id": mess_object_id,
            "role": "CUSTOMER"
        },
        {
            "password": 0
        }
    ).sort("created_at", -1).skip(skip).limit(limit)

    return list(cursor)


def get_pending_pause_requests(mess_id, limit=50):
    """Return pending pause/resume requests for one mess."""
    mess_object_id = _to_object_id(mess_id)

    if mess_object_id is None:
        return []

    limit = max(1, min(int(limit), 100))

    cursor = db.pause_requests.find(
        {
            "mess_id": mess_object_id,
            "status": "PENDING"
        }
    ).sort("created_at", -1).limit(limit)

    return list(cursor)


def get_platform_dashboard_counts():
    """Return platform-wide statistics for authorized Super Admin use."""
    return {
        "total_messes": db.messes.count_documents({}),
        "active_messes": db.messes.count_documents({
            "status": "ACTIVE"
        }),
        "inactive_messes": db.messes.count_documents({
            "status": "INACTIVE"
        }),
        "total_customers": db.users.count_documents({
            "role": "CUSTOMER"
        }),
        "total_staff": db.users.count_documents({
            "role": "STAFF"
        }),
        "active_subscriptions": db.subscriptions.count_documents({
            "status": "ACTIVE"
        }),
        "total_plans": db.plans.count_documents({}),
        "total_bills": db.bills.count_documents({}),
        "total_payments": db.payments.count_documents({}),
    }
