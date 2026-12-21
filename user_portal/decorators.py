"""
Login protection for NityaAahar customer pages.
"""

from functools import wraps

from django.http import HttpResponse
from django.shortcuts import redirect

from pymongo.errors import PyMongoError

from database.user_repository import (
    find_user_by_id,
    find_mess_by_id
)


def customer_login_required(view_function):
    """
    Allow access only to logged-in, active customers
    who belong to an active mess.
    """

    @wraps(view_function)
    def check_customer(request, *args, **kwargs):

        # Get the logged-in user's ID from the session.
        user_id = request.session.get("user_id")

        if not user_id:
            return redirect("/user/login/")

        try:
            # Find the customer in MongoDB.
            customer = find_user_by_id(user_id)

            # Check whether the customer exists and is active.
            if (
                customer is None
                or customer.get("role") != "CUSTOMER"
                or customer.get("status") != "ACTIVE"
                or not customer.get("mess_id")
            ):
                request.session.flush()
                return redirect("/user/login/")

            # Find the customer's mess.
            mess = find_mess_by_id(customer.get("mess_id"))

            # Check whether the mess exists and is active.
            if mess is None or mess.get("status") != "ACTIVE":
                request.session.flush()
                return redirect("/user/login/")

        except (PyMongoError, RuntimeError):
            return HttpResponse(
                "The database is temporarily unavailable. Please try again.",
                status=503
            )

        # Make the verified customer available to the view.
        request.customer = customer

        return view_function(request, *args, **kwargs)

    return check_customer