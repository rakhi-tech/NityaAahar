from bson import ObjectId
from bson.errors import InvalidId

from adminpanel.mongodb import db


def _get_mess_scope(mess_id):
    """Return a validated mess filter."""
    if isinstance(mess_id, ObjectId):
        return {"mess_id": mess_id}

    try:
        return {"mess_id": ObjectId(str(mess_id))}
    except (InvalidId, TypeError):
        raise ValueError("Invalid mess ID.")


def get_customer_report(mess_id=None):
    """Return customer and staff counts."""
    scope = {} if mess_id is None else _get_mess_scope(mess_id)

    return {
        "total_customers": db.users.count_documents({
            **scope, "role": "CUSTOMER"
        }),
        "active_customers": db.users.count_documents({
            **scope, "role": "CUSTOMER", "status": "ACTIVE"
        }),
        "inactive_customers": db.users.count_documents({
            **scope, "role": "CUSTOMER", "status": "INACTIVE"
        }),
        "total_staff": db.users.count_documents({
            **scope, "role": "STAFF"
        }),
    }


def get_subscription_report(mess_id=None):
    """Return subscription counts by status."""
    scope = {} if mess_id is None else _get_mess_scope(mess_id)

    return {
        "total_subscriptions": db.subscriptions.count_documents(scope),
        "active_subscriptions": db.subscriptions.count_documents({
            **scope, "status": "ACTIVE"
        }),
        "inactive_subscriptions": db.subscriptions.count_documents({
            **scope, "status": "INACTIVE"
        }),
        "expired_subscriptions": db.subscriptions.count_documents({
            **scope, "status": "EXPIRED"
        }),
    }


def get_billing_report(mess_id=None):
    """Return bill totals and outstanding amounts."""
    scope = {} if mess_id is None else _get_mess_scope(mess_id)

    pipeline = [
        {"$match": scope},
        {
            "$group": {
                "_id": None,
                "total_bills": {"$sum": 1},
                "total_amount": {"$sum": "$amount"},
                "paid_amount": {"$sum": "$paid_amount"},
                "pending_amount": {"$sum": "$pending_amount"},
            }
        },
    ]

    result = list(db.bills.aggregate(pipeline))

    return result[0] if result else {
        "total_bills": 0,
        "total_amount": 0,
        "paid_amount": 0,
        "pending_amount": 0,
    }


def get_payment_report(mess_id=None):
    """Return payment totals grouped by method."""
    scope = {} if mess_id is None else _get_mess_scope(mess_id)

    pipeline = [
        {"$match": {**scope, "status": "SUCCESS"}},
        {
            "$group": {
                "_id": "$payment_method",
                "payment_method": {"$first": "$payment_method"},
                "total_amount": {"$sum": "$amount"},
                "total_transactions": {"$sum": 1},
            }
        },
    ]

    return list(db.payments.aggregate(pipeline))


def get_tiffin_report(mess_id=None):
    """Return tiffin records grouped by collection and delivery status."""
    scope = {} if mess_id is None else _get_mess_scope(mess_id)

    pipeline = [
        {"$match": scope},
        {
            "$group": {
                "_id": {
                    "tiffin_status": "$tiffin_status",
                    "delivery_status": "$delivery_status",
                },
                "total_records": {"$sum": 1},
            }
        },
    ]

    return list(db.tiffin_records.aggregate(pipeline))


def get_credit_report(mess_id=None):
    """Return credit and debit totals from the credit ledger."""
    scope = {} if mess_id is None else _get_mess_scope(mess_id)

    pipeline = [
        {"$match": scope},
        {
            "$group": {
                "_id": "$type",
                "total_amount": {"$sum": "$amount"},
                "total_transactions": {"$sum": 1},
            }
        },
    ]

    return list(db.credit_ledger.aggregate(pipeline))
