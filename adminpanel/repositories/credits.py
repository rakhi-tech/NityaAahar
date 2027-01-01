from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from bson import ObjectId
from pymongo import ASCENDING, DESCENDING
from pymongo.errors import PyMongoError

from adminpanel.mongodb import client, db


credits_collection = db["credit_ledger"]
users_collection = db["users"]


def ensure_credit_indexes():
    """Create indexes for customer credit history."""
    credits_collection.create_index(
        [
            ("mess_id", ASCENDING),
            ("customer_id", ASCENDING),
            ("created_at", DESCENDING),
        ],
        name="credit_customer_history",
    )


def record_credit(
    customer_id,
    mess_id,
    amount,
    transaction_type,
    recorded_by,
    reference=None,
    notes="",
):
    """
    Atomically update customer credit balance and insert ledger entry.
    Allowed transaction types: CREDIT and DEBIT.
    """
    try:
        customer_object_id = ObjectId(customer_id)
        mess_object_id = ObjectId(mess_id)
        recorded_by_object_id = ObjectId(recorded_by)

        entry_type = str(transaction_type).strip().upper()

        if entry_type not in {"CREDIT", "DEBIT"}:
            return False, "Transaction type must be CREDIT or DEBIT.", None

        try:
            transaction_amount = Decimal(str(amount))
        except (InvalidOperation, TypeError, ValueError):
            return False, "Enter a valid amount.", None

        if not transaction_amount.is_finite() or transaction_amount <= 0:
            return False, "Amount must be greater than zero.", None

        if transaction_amount.as_tuple().exponent < -2:
            return False, "Amount cannot have more than two decimal places.", None

        transaction_amount = transaction_amount.quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP,
        )

        amount_value = float(transaction_amount)

        reference = str(reference or "").strip()
        notes = str(notes or "").strip()

        if len(reference) > 100:
            return False, "Reference cannot exceed 100 characters.", None

        if len(notes) > 500:
            return False, "Notes cannot exceed 500 characters.", None

        now = datetime.now(timezone.utc)

        with client.start_session() as session:

            def transaction_callback(transaction_session):
                customer_filter = {
                    "_id": customer_object_id,
                    "mess_id": mess_object_id,
                    "role": "CUSTOMER",
                }

                customer = users_collection.find_one(
                    customer_filter,
                    session=transaction_session,
                )

                if not customer:
                    raise ValueError("Customer not found in this mess.")

                # Initialize balance for older customer documents.
                if "credit_balance" not in customer:
                    users_collection.update_one(
                        {
                            **customer_filter,
                            "credit_balance": {"$exists": False},
                        },
                        {"$set": {"credit_balance": 0.0}},
                        session=transaction_session,
                    )

                # Debit only when sufficient credit is available.
                balance_filter = dict(customer_filter)

                if entry_type == "DEBIT":
                    balance_filter["credit_balance"] = {
                        "$gte": amount_value
                    }

                balance_update = users_collection.update_one(
                    balance_filter,
                    {
                        "$inc": {
                            "credit_balance": (
                                amount_value
                                if entry_type == "CREDIT"
                                else -amount_value
                            )
                        },
                        "$set": {
                            "credit_balance_updated_at": now,
                        },
                    },
                    session=transaction_session,
                )

                if balance_update.modified_count != 1:
                    raise ValueError(
                        "Insufficient credit balance for this debit."
                    )

                updated_customer = users_collection.find_one(
                    customer_filter,
                    {"credit_balance": 1},
                    session=transaction_session,
                )

                new_balance = float(
                    updated_customer.get("credit_balance", 0)
                )

                ledger_document = {
                    "mess_id": mess_object_id,
                    "customer_id": customer_object_id,
                    "amount": amount_value,
                    "type": entry_type,
                    "balance_after": new_balance,
                    "reference": reference or None,
                    "notes": notes,
                    "recorded_by": recorded_by_object_id,
                    "created_at": now,
                }

                result = credits_collection.insert_one(
                    ledger_document,
                    session=transaction_session,
                )

                ledger_document["_id"] = result.inserted_id

                return {
                    "id": str(result.inserted_id),
                    "customer_id": str(customer_object_id),
                    "mess_id": str(mess_object_id),
                    "type": entry_type,
                    "amount": amount_value,
                    "balance_after": new_balance,
                    "reference": reference or None,
                    "notes": notes,
                    "created_at": now,
                }

            entry = session.with_transaction(transaction_callback)

        return True, "Credit transaction recorded successfully.", entry

    except ValueError as error:
        return False, str(error), None

    except (InvalidOperation, TypeError, KeyError, PyMongoError):
        return False, "Unable to record credit transaction. Please try again.", None


def get_customer_credit_history(customer_id, mess_id, limit=100):
    """Return credit ledger entries for one customer within one mess."""
    try:
        customer_object_id = ObjectId(customer_id)
        mess_object_id = ObjectId(mess_id)

        safe_limit = max(1, min(int(limit), 200))

        records = list(
            credits_collection.find({
                "customer_id": customer_object_id,
                "mess_id": mess_object_id,
            })
            .sort("created_at", DESCENDING)
            .limit(safe_limit)
        )

        for record in records:
            record["id"] = str(record["_id"])
            record["customer_id"] = str(record["customer_id"])
            record["mess_id"] = str(record["mess_id"])
            record["recorded_by"] = str(record.get("recorded_by", ""))

        return records

    except (TypeError, ValueError, PyMongoError):
        return []
