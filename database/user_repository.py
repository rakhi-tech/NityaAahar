
"""
Database operations for NityaAahar customer accounts.

This file communicates with MongoDB using PyMongo.
Django views will call these functions when needed.
"""

from datetime import datetime, timezone

from database.mongo import get_database


def find_active_mess(mess_code):
    """
    Find a mess using its registration code.

    Only active messes can accept new customers.
    """

    db = get_database()

    mess = db.messes.find_one({
        "mess_code": mess_code,
        "status": "ACTIVE"
    })

    return mess


def find_user_by_email(email):
    """
    Check whether a user already has this email address.
    """

    db = get_database()

    user = db.users.find_one({
        "email": email
    })

    return user


def create_customer(full_name, email, phone, password_hash, mess_id):
    """
    Save a new customer account in MongoDB.

    The password_hash parameter must contain a hashed password,
    never the original password.
    """

    db = get_database()

    customer = {
        "full_name": full_name,
        "email": email,
        "phone": phone,
        "password": password_hash,
        "role": "CUSTOMER",
        "mess_id": mess_id,
        "status": "ACTIVE",
        "created_at": datetime.now(timezone.utc)
    }

    result = db.users.insert_one(customer)

    return result.inserted_id
def find_user_by_id(user_id):
    """
    Find a customer using their MongoDB ID.

    Invalid IDs return None instead of causing an error.
    """

    from bson import ObjectId
    from bson.errors import InvalidId

    try:
        object_id = ObjectId(user_id)
    except (InvalidId, TypeError):
        return None

    db = get_database()

    user = db.users.find_one({
        "_id": object_id
    })

    return user
def find_mess_by_id(mess_id):
    """
    Find a mess using its MongoDB ID.
    """

    from bson import ObjectId
    from bson.errors import InvalidId

    try:
        object_id = ObjectId(str(mess_id))
    except (InvalidId, TypeError):
        return None

    db = get_database()

    mess = db.messes.find_one({
        "_id": object_id
    })

    return mess
def find_published_daily_menu(mess_id, service_date):
    """
    Find the published daily menu for a particular mess and date.

    mess_id identifies the customer's mess.
    service_date identifies the date of the menu.
    """

    db = get_database()

    daily_menu = db.daily_menus.find_one({
        "mess_id": mess_id,
        "service_date": service_date,
        "status": "PUBLISHED"
    })

    return daily_menu

def update_customer_profile(user_id, mess_id, full_name, phone):
    """
    Update the name and phone number of one customer.

    The customer ID and mess ID ensure that only the
    correct customer's record can be updated.
    """

    from bson import ObjectId
    from bson.errors import InvalidId

    try:
        customer_id = ObjectId(str(user_id))
    except (InvalidId, TypeError):
        return False

    db = get_database()

    result = db.users.update_one(
        {
            "_id": customer_id,
            "mess_id": mess_id,
            "role": "CUSTOMER",
            "status": "ACTIVE"
        },
        {
            "$set": {
                "full_name": full_name,
                "phone": phone
            }
        }
    )

    return result.modified_count > 0 or result.matched_count > 0
def find_active_customer_subscription(customer_id, mess_id):
    """
    Find the currently active subscription of one customer.

    After finding the subscription, retrieve its assigned plan.
    Both records must belong to the customer's mess.
    """

    from bson import ObjectId
    from bson.errors import InvalidId

    # Convert IDs into MongoDB ObjectId values.
    try:
        customer_object_id = ObjectId(str(customer_id))
        mess_object_id = ObjectId(str(mess_id))
    except (InvalidId, TypeError):
        return None

    db = get_database()

    # Get the current date and time.
    current_time = datetime.now(timezone.utc)

    # Find the customer's active subscription.
    subscription = db.subscriptions.find_one(
        {
            "customer_id": customer_object_id,
            "mess_id": mess_object_id,
            "status": "ACTIVE",
            "start_date": {"$lte": current_time},
            "end_date": {"$gte": current_time}
        },
        sort=[("created_at", -1)]
    )

    if subscription is None:
        return None

    # Find the plan assigned to this subscription.
    plan = db.plans.find_one(
        {
            "_id": subscription.get("plan_id"),
            "mess_id": mess_object_id
        }
    )

    if plan is None:
        return None

    return {
        "subscription": subscription,
        "plan": plan
    }

def find_customer_subscription(customer_id, mess_id):
    """Find the latest active or upcoming subscription for a customer."""
    from bson import ObjectId
    from bson.errors import InvalidId

    try:
        customer_object_id = ObjectId(str(customer_id))
        mess_object_id = ObjectId(str(mess_id))
    except (InvalidId, TypeError):
        return None

    db = get_database()
    current_time = datetime.now(timezone.utc)

    subscription = db.subscriptions.find_one(
        {
            "customer_id": customer_object_id,
            "mess_id": mess_object_id,
            "status": "ACTIVE",
            "end_date": {"$gte": current_time}
        },
        sort=[("start_date", 1)]
    )

    if subscription is None:
        return None

    plan = db.plans.find_one({
        "_id": subscription.get("plan_id"),
        "mess_id": mess_object_id
    })

    if plan is None:
        return None

    return {"subscription": subscription, "plan": plan}


def create_pause_request(
    customer_id,
    mess_id,
    start_date,
    end_date,
    reason
):
    """
    Save a customer's meal pause request in MongoDB.

    Every request belongs to the logged-in customer
    and their assigned mess.
    """

    from bson import ObjectId
    from bson.errors import InvalidId

    try:
        customer_object_id = ObjectId(str(customer_id))
        mess_object_id = ObjectId(str(mess_id))
    except (InvalidId, TypeError):
        return None

    db = get_database()

    current_time = datetime.now(timezone.utc)

    pause_request = {
        "mess_id": mess_object_id,
        "customer_id": customer_object_id,
        "request_type": "PAUSE",
        "start_date": start_date,
        "end_date": end_date,
        "reason": reason,
        "status": "PENDING",
        "created_at": current_time,
        "updated_at": current_time
    }

    result = db.pause_requests.insert_one(pause_request)

    return result.inserted_id


def create_resume_request(
    customer_id,
    mess_id,
    effective_date
):
    """
    Save a customer's meal resume request in MongoDB.
    """

    from bson import ObjectId
    from bson.errors import InvalidId

    try:
        customer_object_id = ObjectId(str(customer_id))
        mess_object_id = ObjectId(str(mess_id))
    except (InvalidId, TypeError):
        return None

    db = get_database()

    current_time = datetime.now(timezone.utc)

    resume_request = {
        "mess_id": mess_object_id,
        "customer_id": customer_object_id,
        "request_type": "RESUME",
        "effective_date": effective_date,
        "status": "PENDING",
        "created_at": current_time,
        "updated_at": current_time
    }

    result = db.pause_requests.insert_one(resume_request)

    return result.inserted_id


def find_customer_pause_requests(customer_id, mess_id):
    """
    Get pause and resume request history for one customer.

    Both customer ID and mess ID are checked so that
    customers cannot view another customer's requests.
    """

    from bson import ObjectId
    from bson.errors import InvalidId

    try:
        customer_object_id = ObjectId(str(customer_id))
        mess_object_id = ObjectId(str(mess_id))
    except (InvalidId, TypeError):
        return []

    db = get_database()

    requests = db.pause_requests.find(
        {
            "customer_id": customer_object_id,
            "mess_id": mess_object_id
        }
    ).sort("created_at", -1)

    return list(requests)
def save_service_preference(
    customer_id,
    mess_id,
    service_date,
    meal_type,
    service_method,
    delivery_address
):
    """
    Save or update a customer's pickup/delivery preference.

    One preference is allowed for each customer,
    service date and meal type.
    """

    from bson import ObjectId
    from bson.errors import InvalidId

    # Convert customer and mess IDs into MongoDB ObjectIds.
    try:
        customer_object_id = ObjectId(str(customer_id))
        mess_object_id = ObjectId(str(mess_id))
    except (InvalidId, TypeError):
        return False

    db = get_database()

    current_time = datetime.now(timezone.utc)

    # Find the existing preference for this meal and date.
    existing_preference = db.service_preferences.find_one({
        "customer_id": customer_object_id,
        "mess_id": mess_object_id,
        "service_date": service_date,
        "meal_type": meal_type
    })

    if existing_preference:

        # Update the existing preference.
        result = db.service_preferences.update_one(
            {
                "_id": existing_preference["_id"],
                "customer_id": customer_object_id,
                "mess_id": mess_object_id
            },
            {
                "$set": {
                    "service_method": service_method,
                    "delivery_address": delivery_address,
                    "updated_at": current_time
                }
            }
        )

        return result.matched_count > 0

    else:

        # Create a new preference.
        preference = {
            "customer_id": customer_object_id,
            "mess_id": mess_object_id,
            "service_date": service_date,
            "meal_type": meal_type,
            "service_method": service_method,
            "delivery_address": delivery_address,
            "created_at": current_time,
            "updated_at": current_time
        }

        result = db.service_preferences.insert_one(preference)

        return result.inserted_id is not None


def find_customer_service_preferences(customer_id, mess_id):
    """
    Get all pickup/delivery preferences for one customer.

    Both customer ID and mess ID are checked to protect
    customer data from unauthorized access.
    """

    from bson import ObjectId
    from bson.errors import InvalidId

    try:
        customer_object_id = ObjectId(str(customer_id))
        mess_object_id = ObjectId(str(mess_id))
    except (InvalidId, TypeError):
        return []

    db = get_database()

    preferences = db.service_preferences.find({
        "customer_id": customer_object_id,
        "mess_id": mess_object_id
    }).sort([
        ("service_date", -1),
        ("created_at", -1)
    ])

    return list(preferences)
def find_customer_tiffin_records(customer_id, mess_id):
    """
    Find all tiffin records for one customer.

    Both customer_id and mess_id are checked
    to protect customer information.
    """

    from bson import ObjectId
    from bson.errors import InvalidId

    # Convert the IDs into MongoDB ObjectId format.
    try:
        customer_object_id = ObjectId(str(customer_id))
        mess_object_id = ObjectId(str(mess_id))

    except (InvalidId, TypeError):
        return []

    # Connect to the MongoDB database.
    db = get_database()

    # Find only this customer's records in this mess.
    records = db.tiffin_records.find({
        "customer_id": customer_object_id,
        "mess_id": mess_object_id
    }).sort([
        ("service_date", -1),
        ("created_at", -1)
    ])

    # Convert the MongoDB result into a Python list.
    return list(records)

def find_customer_bills(customer_id, mess_id):
    """
    Find all bills belonging to one customer in one mess.

    Both IDs are checked to protect customer information.
    """

    from bson import ObjectId
    from bson.errors import InvalidId

    # Convert IDs into MongoDB ObjectId format.
    try:
        customer_object_id = ObjectId(str(customer_id))
        mess_object_id = ObjectId(str(mess_id))

    except (InvalidId, TypeError):
        return []

    # Connect to MongoDB.
    db = get_database()

    # Find only this customer's bills.
    bills = db.bills.find({
        "customer_id": customer_object_id,
        "mess_id": mess_object_id
    }).sort([
        ("created_at", -1)
    ])

    return list(bills)


def find_customer_payments(customer_id, mess_id):
    """
    Find all payment records belonging to one customer.

    Successful, pending and failed payments are included
    so the customer can see their complete payment history.
    """

    from bson import ObjectId
    from bson.errors import InvalidId

    # Convert IDs into MongoDB ObjectId format.
    try:
        customer_object_id = ObjectId(str(customer_id))
        mess_object_id = ObjectId(str(mess_id))

    except (InvalidId, TypeError):
        return []

    # Connect to MongoDB.
    db = get_database()

    # Find only this customer's payment records.
    payments = db.payments.find({
        "customer_id": customer_object_id,
        "mess_id": mess_object_id
    }).sort([
        ("payment_date", -1),
        ("created_at", -1)
    ])

    return list(payments)
def find_customer_credit_transactions(customer_id, mess_id):
    """
    Find credit ledger entries belonging to one customer in one mess.
    Translate Admin ledger types for the existing Customer Portal.
    """

    from bson import ObjectId
    from bson.errors import InvalidId

    try:
        customer_object_id = ObjectId(str(customer_id))
        mess_object_id = ObjectId(str(mess_id))
    except (InvalidId, TypeError):
        return []

    db = get_database()

    transactions = list(
        db.credit_ledger.find({
            "customer_id": customer_object_id,
            "mess_id": mess_object_id,
        }).sort("created_at", -1)
    )

    for transaction in transactions:
        ledger_type = str(transaction.get("type", "")).upper()

        if ledger_type == "CREDIT":
            transaction["transaction_type"] = "CREDIT_ADD"
        elif ledger_type == "DEBIT":
            transaction["transaction_type"] = "CREDIT_USE"
        else:
            transaction["transaction_type"] = ledger_type

    return transactions

def find_customer_notifications(customer_id, mess_id):
    """
    Find notifications belonging to one customer in one mess.

    Both IDs are checked to protect customer information.
    """

    from bson import ObjectId
    from bson.errors import InvalidId

    # Convert IDs into MongoDB ObjectId format.
    try:
        customer_object_id = ObjectId(str(customer_id))
        mess_object_id = ObjectId(str(mess_id))

    except (InvalidId, TypeError):
        return []

    # Connect to MongoDB.
    db = get_database()

    # Find only this customer's notifications.
    notifications = db.notifications.find({
        "customer_id": customer_object_id,
        "mess_id": mess_object_id
    }).sort([
        ("created_at", -1)
    ])

    # Return notifications as a Python list.
    return list(notifications)