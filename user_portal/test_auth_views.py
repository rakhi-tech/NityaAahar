"""
Automated tests for NityaAahar customer registration and login.

These tests use mocked MongoDB functions.
They do not create or modify real MongoDB records.
"""

from unittest.mock import patch

from django.contrib.auth.hashers import check_password
from django.contrib.sessions.middleware import SessionMiddleware
from django.test import RequestFactory, SimpleTestCase

from user_portal import views


class CustomerAuthenticationViewTests(SimpleTestCase):
    """Tests for customer registration and login."""

    def setUp(self):
        """Prepare a request factory for each test."""
        self.factory = RequestFactory()

    def create_request(self, method="GET", path="/user/login/", data=None):
        """Create a request with a working Django session."""

        if method == "POST":
            request = self.factory.post(path, data or {})
        else:
            request = self.factory.get(path)

        middleware = SessionMiddleware(lambda req: None)
        middleware.process_request(request)
        request.session.save()

        return request

    @patch("user_portal.views.render")
    @patch("user_portal.views.create_customer")
    @patch("user_portal.views.find_user_by_email")
    @patch("user_portal.views.find_active_mess")
    def test_customer_can_register_successfully(
        self,
        mock_find_mess,
        mock_find_user,
        mock_create_customer,
        mock_render,
    ):
        """A valid customer should be registered."""

        request = self.create_request(
            method="POST",
            path="/user/register/",
            data={
                "full_name": "Demo Customer",
                "phone": "9876543210",
                "email": "demo@example.com",
                "mess_code": "MESS123",
                "password": "SecurePass123",
                "confirm_password": "SecurePass123",
            },
        )

        mock_find_mess.return_value = {
            "_id": "mess-123",
            "status": "ACTIVE",
        }

        mock_find_user.return_value = None

        mock_render.return_value = None

        views.register_page(request)

        mock_find_mess.assert_called_once_with("MESS123")
        mock_find_user.assert_called_once_with("demo@example.com")
        mock_create_customer.assert_called_once()

        # Confirm that the stored password is hashed.
        saved_password = mock_create_customer.call_args.kwargs[
            "password_hash"
        ]

        self.assertNotEqual(saved_password, "SecurePass123")
        self.assertTrue(
            check_password("SecurePass123", saved_password)
        )

    @patch("user_portal.views.render")
    @patch("user_portal.views.create_customer")
    @patch("user_portal.views.find_user_by_email")
    @patch("user_portal.views.find_active_mess")
    def test_registration_rejects_duplicate_email(
        self,
        mock_find_mess,
        mock_find_user,
        mock_create_customer,
        mock_render,
    ):
        """An existing email must not create another account."""

        request = self.create_request(
            method="POST",
            path="/user/register/",
            data={
                "full_name": "Demo Customer",
                "phone": "9876543210",
                "email": "demo@example.com",
                "mess_code": "MESS123",
                "password": "SecurePass123",
                "confirm_password": "SecurePass123",
            },
        )

        mock_find_mess.return_value = {
            "_id": "mess-123",
            "status": "ACTIVE",
        }

        mock_find_user.return_value = {
            "_id": "existing-customer",
            "email": "demo@example.com",
        }

        mock_render.return_value = None

        views.register_page(request)

        mock_create_customer.assert_not_called()

        render_context = mock_render.call_args.args[2]

        self.assertIn(
            "An account with this email already exists.",
            render_context["errors"],
        )

    @patch("user_portal.views.render")
    @patch("user_portal.views.create_customer")
    @patch("user_portal.views.find_active_mess")
    def test_registration_rejects_invalid_phone(
        self,
        mock_find_mess,
        mock_create_customer,
        mock_render,
    ):
        """An invalid mobile number must be rejected."""

        request = self.create_request(
            method="POST",
            path="/user/register/",
            data={
                "full_name": "Demo Customer",
                "phone": "12345",
                "email": "demo@example.com",
                "mess_code": "MESS123",
                "password": "SecurePass123",
                "confirm_password": "SecurePass123",
            },
        )

        mock_render.return_value = None

        views.register_page(request)

        mock_find_mess.assert_not_called()
        mock_create_customer.assert_not_called()

        render_context = mock_render.call_args.args[2]

        self.assertIn(
            "Please enter a valid 10-digit Indian mobile number.",
            render_context["errors"],
        )

    @patch("user_portal.views.render")
    @patch("user_portal.views.find_user_by_email")
    def test_active_customer_can_login(
        self,
        mock_find_user,
        mock_render,
    ):
        """A customer with correct credentials can log in."""

        from django.contrib.auth.hashers import make_password

        request = self.create_request(
            method="POST",
            path="/user/login/",
            data={
                "email": "demo@example.com",
                "password": "SecurePass123",
            },
        )

        mock_find_user.return_value = {
            "_id": "customer-123",
            "email": "demo@example.com",
            "password": make_password("SecurePass123"),
            "role": "CUSTOMER",
            "status": "ACTIVE",
        }

        response = views.login_page(request)

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, "/user/dashboard/")
        self.assertEqual(request.session["user_id"], "customer-123")

        mock_find_user.assert_called_once_with("demo@example.com")
        mock_render.assert_not_called()

    @patch("user_portal.views.render")
    @patch("user_portal.views.find_user_by_email")
    def test_login_rejects_incorrect_password(
        self,
        mock_find_user,
        mock_render,
    ):
        """An incorrect password must not create a login session."""

        from django.contrib.auth.hashers import make_password

        request = self.create_request(
            method="POST",
            path="/user/login/",
            data={
                "email": "demo@example.com",
                "password": "WrongPassword123",
            },
        )

        mock_find_user.return_value = {
            "_id": "customer-123",
            "email": "demo@example.com",
            "password": make_password("SecurePass123"),
            "role": "CUSTOMER",
            "status": "ACTIVE",
        }

        mock_render.return_value = None

        views.login_page(request)

        self.assertIsNone(request.session.get("user_id"))

        render_context = mock_render.call_args.args[2]

        self.assertIn(
            "Invalid email or password.",
            render_context["errors"],
        )

    @patch("user_portal.views.render")
    @patch("user_portal.views.find_user_by_email")
    def test_inactive_customer_cannot_login(
        self,
        mock_find_user,
        mock_render,
    ):
        """An inactive customer must not receive a login session."""

        request = self.create_request(
            method="POST",
            path="/user/login/",
            data={
                "email": "inactive@example.com",
                "password": "SecurePass123",
            },
        )

        mock_find_user.return_value = {
            "_id": "customer-456",
            "email": "inactive@example.com",
            "password": "unused-password-hash",
            "role": "CUSTOMER",
            "status": "INACTIVE",
        }

        mock_render.return_value = None

        views.login_page(request)

        self.assertIsNone(request.session.get("user_id"))

        render_context = mock_render.call_args.args[2]

        self.assertIn(
            "Your account is inactive. Please contact your mess.",
            render_context["errors"],
        )
