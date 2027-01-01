from datetime import date

from bson import ObjectId
from bson.errors import InvalidId

from adminpanel.mongodb import db


def save_daily_menu(mess_id, service_date, meals, status="PUBLISHED"):
    """
    Create or update one daily menu for a mess and service date.
    """

    try:
        mess_object_id = (
            mess_id if isinstance(mess_id, ObjectId)
            else ObjectId(str(mess_id))
        )
    except (InvalidId, TypeError):
        raise ValueError("Invalid mess ID.")

    try:
        parsed_date = date.fromisoformat(str(service_date))
    except (ValueError, TypeError):
        raise ValueError("Invalid service date.")

    if not isinstance(meals, dict):
        raise ValueError("Invalid meal information.")

    allowed_meals = {"BREAKFAST", "LUNCH", "DINNER"}
    clean_meals = {}

    for meal_name, items in meals.items():
        meal_name = str(meal_name).strip().upper()

        if meal_name not in allowed_meals:
            raise ValueError("Invalid meal type.")

        if not isinstance(items, list):
            raise ValueError("Meal items must be a list.")

        clean_items = [
            str(item).strip()
            for item in items
            if str(item).strip()
        ]

        if any(len(item) > 100 for item in clean_items):
            raise ValueError("Each menu item must be 100 characters or fewer.")

        clean_meals[meal_name] = clean_items

    status = str(status).strip().upper()

    if status not in {"DRAFT", "PUBLISHED"}:
        raise ValueError("Invalid menu status.")

    db.daily_menus.update_one(
        {
            "mess_id": mess_object_id,
            "service_date": parsed_date.isoformat(),
        },
        {
            "$set": {
                "meals": clean_meals,
                "status": status,
            },
            "$setOnInsert": {
                "mess_id": mess_object_id,
                "service_date": parsed_date.isoformat(),
            },
        },
        upsert=True,
    )

    return True
