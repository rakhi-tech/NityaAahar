
# NityaAahar — Technical Architecture

## 1. Introduction

NityaAahar is a web-based Mess and Tiffin Services Management System. It provides a centralized platform for customer services and mess operations.

The application is designed using Django and Python, with MongoDB as its database and PyMongo as the official Python driver for database operations.

> **Implementation status:** This document describes the agreed target
> architecture for NityaAahar. Individual components and features must
> be verified against the integrated application before being considered
> implemented or production-ready.

## 2. Technology Stack

| Layer | Technology | Responsibility |
|---|---|---|
| Frontend | HTML5 | Page structure |
| Styling | External CSS | Layout and visual design |
| Client-side logic | Vanilla JavaScript | Browser interactions |
| Backend | Python and Django | Routing, views and application logic |
| Database access | PyMongo | MongoDB CRUD operations |
| Database | MongoDB | Application data storage |

The project does not use React, Angular, Vue or a relational database for application data.

## 3. Application Architecture

The application follows a layered architecture:

```text
User Browser
     |
     v
HTML + CSS + JavaScript
     |
     v
Django URL Configuration
     |
     v
Django Views
     |
     v
Validation and Authorization
     |
     v
Service Layer
     |
     v
PyMongo Repository Layer
     |
     v
MongoDB Database
```

### Frontend Layer

The frontend provides customer and administrative interfaces using HTML templates, external CSS and vanilla JavaScript.

### Django Layer

Django manages URL routing, HTTP requests, views, templates, middleware and sessions.

### Validation and Authorization Layer

This layer validates user input and checks authentication, user roles and mess-level access permissions.

### Repository Layer

PyMongo repositories handle database operations such as inserting, reading, updating and deleting application records.

### Database Layer

MongoDB stores customer, mess, subscription, meal, billing and operational information in collections.

## 4. Database Architecture

MongoDB is used as the primary application database.

The proposed collections include:

- `users`
- `messes`
- `meal_plans`
- `subscriptions`
- `pause_requests`
- `daily_service_choices`
- `meal_plans_daily`
- `tiffin_records`
- `invoices`
- `payment_transactions`
- `credit_ledger`
- `audit_logs`

Documents use MongoDB ObjectId identifiers and consistent references between related records.

The collection design may be refined during implementation while preserving the agreed data contracts.

## 5. Authentication and Authorization

The system defines four roles:

| Role | Access |
|---|---|
| CUSTOMER | Own profile, subscription and customer services |
| MESS_OWNER | Own mess operations and records |
| STAFF | Authorized operational tasks for assigned mess |
| SUPER_ADMIN | Platform-level account and mess administration |

Access control is enforced on the server side.

Customer requests must use the authenticated customer's identity rather than trusting a customer ID supplied by the browser.

Mess-level database operations must be scoped to the authorized `mess_id`.

## 6. Security Measures

The application follows these security principles:

- Passwords are stored using secure password hashing.
- Django CSRF protection is used for state-changing requests.
- User input is validated on the server.
- MongoDB credentials and application secrets are stored in environment variables.
- `.env` files and database backups are excluded from Git.
- Protected operations enforce role and ownership checks.
- Sensitive customer information is restricted to authorized users.
- Important administrative and financial actions are recorded in audit logs.

## 7. Important Business Logic

### Daily Meal Planning

Expected meal quantities are calculated using active subscriptions, applicable meal preferences, service dates and approved pause requests.

Registered customer count alone is not used as the daily meal requirement.

### Pause and Resume

Pause requests must follow the one-day advance rule and the cutoff configured by the respective mess.

Approved pauses are excluded from meal calculations. Resume dates determine when service becomes active again.

### Pickup and Delivery

Pickup and delivery are managed for the applicable meal and service slot.

The system maintains separate statuses for pickup collection and delivery progress.

### Billing and Credits

Bills display the applicable amount, payments and pending balance.

Payment history is preserved. Credit additions, adjustments and usage are maintained as ledger entries rather than silently overwriting previous transactions.

## 8. Environment Configuration

The application reads configuration from environment variables.

Expected variable names include:

- `DJANGO_SECRET_KEY`
- `DJANGO_DEBUG`
- `ALLOWED_HOSTS`
- `MONGODB_URI`
- `MONGODB_DATABASE`

Actual credentials must never be included in this documentation or committed to the repository.

## 9. Development and Integration

The project is developed by two partners:

- Partner A develops the customer-facing User Portal.
- Partner B develops the Admin Portal.

Shared components such as Django settings, database utilities, authentication, permissions and common templates must follow agreed integration contracts.

Changes should be reviewed before integration into the stable main branch.

## 10. Testing

Testing should cover:

- Authentication and session handling.
- Role-based access restrictions.
- Customer and mess data isolation.
- MongoDB CRUD operations.
- Pause and resume eligibility.
- Daily meal calculations.
- Pickup and delivery status handling.
- Billing, payments and credit calculations.
- Invalid input and unauthorized requests.

The application should only be considered verified after the relevant tests have actually passed.

## 11. Future Maintenance

The architecture is intended to support maintainable development through separated responsibilities, reusable database repositories, consistent data contracts and documented security rules.

Any change to shared database fields, authentication or permissions should be reviewed by both partners before integration.
