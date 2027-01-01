from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from bson import ObjectId
from bson.errors import InvalidId
from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError, PyMongoError

from adminpanel.repositories.billing import get_billing_collections
from adminpanel.mongodb import client


ALLOWED_PAYMENT_METHODS = {"CASH", "UPI"}


def record_payment(
    bill_id,
    admin_user,
    amount,
    payment_method,
    transaction_reference=None,
    notes="",
):
    """
    Record a payment and update its bill atomically.

    Allowed methods: CASH and UPI.
    Payment history is stored as an independent ledger entry.
    """

    if admin_user.get("role") not in {"MESS_OWNER", "SUPER_ADMIN"}:
        return False, "You do not have permission to record payments.", None

    try:
        bill_object_id = ObjectId(bill_id)
        admin_object_id = ObjectId(admin_user["user_id"])

        mess_object_id = (
            ObjectId(admin_user["mess_id"])
            if admin_user.get("mess_id")
            else None
        )

        method = str(payment_method).strip().upper()

        if method not in ALLOWED_PAYMENT_METHODS:
            return False, "Payment method must be CASH or UPI.", None

        try:
            payment_amount = Decimal(str(amount))
        except (InvalidOperation, TypeError, ValueError):
            return False, "Enter a valid payment amount.", None

        if not payment_amount.is_finite() or payment_amount <= 0:
            return False, "Payment amount must be greater than zero.", None

        if payment_amount.as_tuple().exponent < -2:
            return False, "Payment amount cannot have more than two decimal places.", None

        payment_amount = payment_amount.quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP,
        )

        reference = (
            str(transaction_reference).strip()
            if transaction_reference is not None
            else ""
        )

        if method == "UPI" and not reference:
            return False, "UPI transaction reference is required.", None

        if method == "CASH":
            reference = None

        if len(reference or "") > 100:
            return False, "Transaction reference is too long.", None

        if len(str(notes)) > 500:
            return False, "Notes cannot exceed 500 characters.", None

        bills_collection, payments_collection = get_billing_collections()

        now = datetime.now(timezone.utc)

        with client.start_session() as session:

            def transaction_callback(transaction_session):

                bill_filter = {
                    "_id": bill_object_id,
                }

                if admin_user["role"] != "SUPER_ADMIN":
                    if not mess_object_id:
                        raise ValueError("Mess access is not configured.")

                    bill_filter["mess_id"] = mess_object_id

                bill = bills_collection.find_one(
                    bill_filter,
                    session=transaction_session,
                )

                if not bill:
                    raise ValueError("Bill not found.")

                if bill.get("status") == "CANCELLED":
                    raise ValueError("Cancelled bills cannot receive payments.")

                try:
                    total_amount = Decimal(str(bill.get("amount", 0)))
                    paid_amount = Decimal(str(bill.get("paid_amount", 0)))
                except (InvalidOperation, TypeError, ValueError):
                    raise ValueError("Bill amount information is invalid.")

                pending_amount = total_amount - paid_amount

                if pending_amount <= 0:
                    raise ValueError("This bill is already fully paid.")

                if payment_amount > pending_amount:
                    raise ValueError("Payment exceeds the pending bill amount.")

                payment_document = {
                    "mess_id": bill["mess_id"],
                    "bill_id": bill["_id"],
                    "customer_id": bill["customer_id"],
                    "subscription_id": bill["subscription_id"],
                    "amount": float(payment_amount),
                    "payment_method": method,
                    "transaction_reference": reference,
                    "notes": str(notes).strip(),
                    "status": "SUCCESS",
                    "currency": bill.get("currency", "INR"),
                    "recorded_by": admin_object_id,
                    "created_at": now,
                }

                payment_result = payments_collection.insert_one(
                    payment_document,
                    session=transaction_session,
                )
                payment_document["_id"] = payment_result.inserted_id

                new_paid_amount = paid_amount + payment_amount
                new_pending_amount = total_amount - new_paid_amount

                new_status = (
                    "PAID"
                    if new_pending_amount == 0
                    else "PARTIAL"
                )

                updated_bill = bills_collection.find_one_and_update(
                    {
                        **bill_filter,
                        "paid_amount": bill.get("paid_amount", 0),
                    },
                    {
                        "$set": {
                            "paid_amount": float(new_paid_amount),
                            "pending_amount": float(new_pending_amount),
                            "status": new_status,
                            "updated_at": now,
                        }
                    },
                    return_document=ReturnDocument.AFTER,
                    session=transaction_session,
                )

                if not updated_bill:
                    raise ValueError(
                        "Bill changed during payment. Please try again."
                    )

                payment_document["bill_id"] = str(bill["_id"])
                payment_document["payment_id"] = str(
                    payment_document.get("_id", "")
                )

                return payment_document

            payment = session.with_transaction(transaction_callback)

        return True, "Payment recorded successfully.", payment

    except DuplicateKeyError:
        return False, "This UPI transaction reference has already been used.", None

    except ValueError as error:
        return False, str(error), None

    except (InvalidOperation, TypeError, KeyError, PyMongoError):
        return False, "Unable to record payment. Please try again.", None


def get_bill_payment_history(bill_id, mess_id=None):
    """
    Return successful payment records for one authorized bill.
    """
    try:
        bill_object_id = ObjectId(bill_id)

        payment_filter = {
            "bill_id": bill_object_id,
            "status": "SUCCESS",
        }

        if mess_id is not None:
            payment_filter["mess_id"] = ObjectId(mess_id)

        _, payments_collection = get_billing_collections()

        payments = list(
            payments_collection.find(payment_filter)
            .sort("created_at", -1)
            .limit(100)
        )

        for payment in payments:
            payment["id"] = str(payment["_id"])
            payment["amount"] = float(payment.get("amount", 0))

        return payments

    except (InvalidId, TypeError, ValueError, PyMongoError):
        return []

