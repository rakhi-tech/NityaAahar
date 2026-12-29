from datetime import datetime
from decimal import Decimal, InvalidOperation

from bson import ObjectId
from pymongo.errors import DuplicateKeyError, PyMongoError

from adminpanel.mongodb import db


def generate_subscription_bill(subscription_id, admin_user):
    """
    Manually generate one bill for a subscription.
    One bill per subscription is enforced by a unique MongoDB index.
    """
    if admin_user.get("role") not in {"MESS_OWNER", "SUPER_ADMIN"}:
        return False, "You do not have permission to generate bills.", None

    try:
        subscription_object_id = ObjectId(subscription_id)
        mess_object_id = (
            ObjectId(admin_user["mess_id"])
            if admin_user.get("mess_id")
            else None
        )

        subscription_filter = {
            "_id": subscription_object_id,
            "status": "ACTIVE",
        }

        if admin_user["role"] != "SUPER_ADMIN":
            if not mess_object_id:
                return False, "Mess access is not configured.", None
            subscription_filter["mess_id"] = mess_object_id

        subscription = db.subscriptions.find_one(subscription_filter)

        if not subscription:
            return False, "Active subscription not found.", None

        plan = db.plans.find_one({
            "_id": subscription.get("plan_id"),
            "mess_id": subscription.get("mess_id"),
            "status": "ACTIVE",
        })

        if not plan:
            return False, "Active subscription plan not found.", None

        customer = db.users.find_one({
            "_id": subscription.get("customer_id"),
            "mess_id": subscription.get("mess_id"),
            "role": "CUSTOMER",
            "status": "ACTIVE",
        })

        if not customer:
            return False, "Active customer not found.", None

        try:
            amount = Decimal(str(plan.get("price", 0)))
        except (InvalidOperation, TypeError, ValueError):
            return False, "Invalid plan price.", None

        if not amount.is_finite() or amount <= 0:
            return False, "Plan price must be greater than zero.", None

        if amount.as_tuple().exponent < -2:
            return False, "Plan price cannot have more than two decimal places.", None

        now = datetime.now().astimezone()

        bill = {
            "mess_id": subscription["mess_id"],
            "customer_id": subscription["customer_id"],
            "subscription_id": subscription["_id"],
            "plan_id": plan["_id"],
            "plan_name": plan.get("plan_name", ""),
            "customer_name": customer.get("full_name", ""),
            "customer_email": customer.get("email", ""),
            "amount": float(amount),
            "paid_amount": 0.0,
            "pending_amount": float(amount),
            "status": "PENDING",
            "currency": "INR",
            "billing_period_start": subscription.get("start_date"),
            "billing_period_end": subscription.get("end_date"),
            "created_at": now,
            "updated_at": now,
            "created_by": ObjectId(admin_user["user_id"]),
        }

        result = db.bills.insert_one(bill)
        bill["_id"] = result.inserted_id

        return True, "Bill generated successfully.", bill

    except DuplicateKeyError:
        return False, "A bill already exists for this subscription.", None
    except (InvalidOperation, ValueError, TypeError, PyMongoError, KeyError):
        return False, "Unable to generate bill. Please check the subscription data.", None
