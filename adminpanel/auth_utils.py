
"""
Admin authentication and session utilities for NityaAahar.

Admin accounts are stored in MongoDB.
Django password hashers verify passwords.
Only authorized admin roles can access the admin portal.
"""

from functools import wraps

from bson import ObjectId
from bson.errors import InvalidId

from django.contrib.auth.hashers import check_password
from django.shortcuts import redirect

from adminpanel.mongodb import db


ADMIN_ROLES = {"MESS_OWNER", "STAFF", "SUPER_ADMIN"}

SESSION_USER_ID = "admin_user_id"


def authenticate_admin(email, password):
    """
    Verify an active admin account and password.

    Returns:
        dict: Admin identity if credentials are valid.
        None: If credentials are invalid or account is unauthorized.
    """

    if not isinstance(email, str) or not isinstance(password, str):
        return None

    email = email.strip().lower()

    if not email or not password:
        return None

    user = db.users.find_one({
        "email": email,
        "role": {"$in": list(ADMIN_ROLES)},
        "status": "ACTIVE",
    })

    if not user:
        return None

    stored_password = user.get("password")

    if not isinstance(stored_password, str):
        return None

    try:
        password_valid = check_password(password, stored_password)
    except (ValueError, TypeError):
        return None

    if not password_valid:
        return None

    role = user.get("role")
    mess_id = user.get("mess_id")

    # Owners and staff must belong to a mess.
    if role in {"MESS_OWNER", "STAFF"} and not mess_id:
        return None

    return {
        "user_id": str(user["_id"]),
        "role": role,
        "mess_id": str(mess_id) if mess_id else None,
    }


def start_admin_session(request, admin_data):
    """Create a fresh session for an authenticated admin."""

    request.session.flush()

    request.session[SESSION_USER_ID] = admin_data["user_id"]
    request.session.set_expiry(3600)


def end_admin_session(request):
    """Clear the current admin session."""

    request.session.flush()


def get_current_admin(request):
    """
    Reload the admin account from MongoDB on each protected request.
    This detects accounts that have been deactivated or had roles changed.
    """

    user_id = request.session.get(SESSION_USER_ID)

    if not user_id:
        return None

    try:
        object_id = ObjectId(user_id)
    except (InvalidId, TypeError):
        return None

    user = db.users.find_one(
        {
            "_id": object_id,
            "role": {"$in": list(ADMIN_ROLES)},
            "status": "ACTIVE",
        },
        {
            "password": 0,
        }
    )

    if not user:
        return None

    role = user.get("role")
    mess_id = user.get("mess_id")

    if role in {"MESS_OWNER", "STAFF"} and not mess_id:
        return None

    return {
        "user_id": str(user["_id"]),
        "role": role,
        "mess_id": str(mess_id) if mess_id else None,
    }


def admin_required(view_func):
    """
    Protect a Django view from unauthenticated admin access.

    The authenticated admin identity is available as:
        request.admin_user
    """

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):

        admin_user = get_current_admin(request)

        if not admin_user:
            request.session.flush()
            return redirect("admin_login")

        request.admin_user = admin_user

        return view_func(request, *args, **kwargs)

    return wrapper
