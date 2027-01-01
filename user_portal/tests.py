
"""
Automated tests for NityaAahar customer login protection.

These tests use mocked MongoDB functions.
They do not create, update or delete real MongoDB records.
"""

from unittest.mock import patch

from django.http import HttpResponse
from django.test import RequestFactory, SimpleTestCase
from django.contrib.sessions.middleware import SessionMiddleware

from pymongo.errors import PyMongoError

from user_portal.decorators import customer_login_required


# A simple protected page used only for testing the decorator.
@customer_login_required
def sample_customer_page(request):
    return HttpResponse("Customer page opened successfully.")


class CustomerLoginRequiredTests(SimpleTestCase):

    def setUp(self):
        """Prepare a request factory for every test."""
        self.factory = RequestFactory()

    def create_request(self, user_id=None):
        """
        Create a request and attach a session.

        The session behaves like a normal Django session,
        but no real login or database operation is required.
        """
        request = self.factory.get("/user/dashboard/")

        middleware = SessionMiddleware(lambda req: None)
        middleware.process_request(request)

        if user_id:
            request.session["user_id"] = user_id

        return request

    @patch("user_portal.decorators.find_user_by_id")
    @patch("user_portal.decorators.find_mess_by_id")
    def test_user_without_login_is_redirected(
        self, mock_find_mess, mock_find_user
    ):
        """A visitor without a session must be redirected to login."""

        request = self.create_request()

        response = sample_customer_page(request)

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, "/user/login/")

        mock_find_user.assert_not_called()
        mock_find_mess.assert_not_called()

    @patch("user_portal.decorators.find_user_by_id")
    @patch("user_portal.decorators.find_mess_by_id")
    def test_active_customer_can_open_protected_page(
        self, mock_find_mess, mock_find_user
    ):
        """An active customer belonging to an active mess is allowed."""

        request = self.create_request("customer-123")

        mock_find_user.return_value = {
            "_id": "customer-123",
            "role": "CUSTOMER",
            "status": "ACTIVE",
            "mess_id": "mess-123",
        }

        mock_find_mess.return_value = {
            "_id": "mess-123",
            "status": "ACTIVE",
        }

        response = sample_customer_page(request)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.content.decode(),
            "Customer page opened successfully."
        )

        self.assertEqual(
            request.customer["role"],
            "CUSTOMER"
        )

        mock_find_user.assert_called_once_with("customer-123")
        mock_find_mess.assert_called_once_with("mess-123")

    @patch("user_portal.decorators.find_user_by_id")
    @patch("user_portal.decorators.find_mess_by_id")
    def test_inactive_customer_is_blocked(
        self, mock_find_mess, mock_find_user
    ):
        """An inactive customer must not access protected pages."""

        request = self.create_request("customer-123")

        mock_find_user.return_value = {
            "_id": "customer-123",
            "role": "CUSTOMER",
            "status": "INACTIVE",
            "mess_id": "mess-123",
        }

        response = sample_customer_page(request)

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, "/user/login/")

        self.assertIsNone(request.session.get("user_id"))
        mock_find_mess.assert_not_called()

    @patch("user_portal.decorators.find_user_by_id")
    @patch("user_portal.decorators.find_mess_by_id")
    def test_inactive_mess_blocks_customer(
        self, mock_find_mess, mock_find_user
    ):
        """A customer cannot access pages if their mess is inactive."""

        request = self.create_request("customer-123")

        mock_find_user.return_value = {
            "_id": "customer-123",
            "role": "CUSTOMER",
            "status": "ACTIVE",
            "mess_id": "mess-123",
        }

        mock_find_mess.return_value = {
            "_id": "mess-123",
            "status": "INACTIVE",
        }

        response = sample_customer_page(request)

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, "/user/login/")

        self.assertIsNone(request.session.get("user_id"))

    @patch("user_portal.decorators.find_user_by_id")
    def test_database_error_returns_service_unavailable(
        self, mock_find_user
    ):
        """A MongoDB error must return HTTP 503."""

        request = self.create_request("customer-123")

        mock_find_user.side_effect = PyMongoError(
            "Temporary database connection problem"
        )

        response = sample_customer_page(request)

        self.assertEqual(response.status_code, 503)

        self.assertIn(
            "database is temporarily unavailable",
            response.content.decode()
        )
