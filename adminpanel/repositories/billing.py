from datetime import datetime, timezone as datetime_timezone

from pymongo import ASCENDING
from pymongo.errors import PyMongoError

from adminpanel.mongodb import db


bills_collection = db["bills"]
payments_collection = db["payments"]


def ensure_billing_indexes():
    """
    Create indexes that prevent duplicate bills and payment references.
    Call this during controlled setup, not on every page request.
    """
    bills_collection.create_index(
        [
            ("mess_id", ASCENDING),
            ("subscription_id", ASCENDING),
        ],
        unique=True,
        name="unique_bill_per_subscription",
    )

    payments_collection.create_index(
        [
            ("mess_id", ASCENDING),
            ("transaction_reference", ASCENDING),
        ],
        unique=True,
        partialFilterExpression={
            "transaction_reference": {"$type": "string"}
        },
        name="unique_payment_reference_per_mess",
    )


def get_billing_collections():
    """Return billing collection handles for authorized service functions."""
    return bills_collection, payments_collection
