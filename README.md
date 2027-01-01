# NityaAahar
### Mess & Tiffin Services Management System

A web-based platform for digitizing and managing mess and tiffin service operations through centralized customer management, meal planning, tiffin tracking, billing and administrative workflows.

---

## Table of Contents

1. [Introduction](#introduction)
2. [Problem Statement](#problem-statement)
3. [Proposed Solution](#proposed-solution)
4. [Project Objectives](#project-objectives)
5. [Key Features](#key-features)
6. [System Modules](#system-modules)
7. [User Roles](#user-roles-and-permissions)
8. [Technology Stack](#technology-stack)
9. [System Architecture](#system-architecture)
10. [Database Design](#database-design)
11. [Project Structure](#project-structure)
12. [Installation and Setup](#installation-and-setup)
13. [Environment Configuration](#environment-configuration)
14. [Running the Application](#running-the-application)
15. [Security](#security)
16. [Testing](#testing)
17. [Screenshots](#screenshots)
18. [Team Contributions](#team-contributions)
19. [Future Scope](#future-scope)
20. [Conclusion](#conclusion)

---

## Introduction

NityaAahar – Mess & Tiffin Services Management System is a web-based application designed to simplify the daily operations of mess and tiffin service providers.

Many mess businesses manage customer information, subscriptions, meal requirements, pause requests, tiffin collection and payments manually. NityaAahar aims to bring these activities together in a centralized digital platform.

The system provides two major portals:

- **User Portal:** Allows customers to manage their profiles, subscriptions, meal preferences, pause requests, tiffin status, bills and credits.
- **Admin Portal:** Allows mess owners and authorized staff to manage customers, meal plans, subscriptions, meal preparation, tiffin operations, payments and reports.

The application is designed to improve operational efficiency, maintain accurate records and support better food preparation planning.

## Problem Statement

Traditional mess and tiffin services often depend on notebooks, phone calls and WhatsApp messages to manage their daily activities.

This approach can create several difficulties:

- Maintaining customer and subscription records manually.
- Calculating daily breakfast, lunch and dinner requirements.
- Managing customer pause and resume requests.
- Tracking pickup, delivery and tiffin collection.
- Maintaining bills, payments and pending balances.
- Recording customer credits and additional payments.
- Preparing accurate operational and financial reports.
- Preventing unauthorized access to customer information.

NityaAahar addresses these problems through a centralized web-based management system.

## Proposed Solution

The proposed system digitizes important mess and tiffin operations using Django and MongoDB.

Customers can access their service information through the User Portal, while mess owners and authorized staff can manage business operations through the Admin Portal.

The system supports role-based access, centralized data management, daily meal planning, billing records and operational reporting.

## Project Objectives

1. Digitize customer, mess and subscription records.
2. Simplify breakfast, lunch and dinner planning.
3. Provide customer pause and resume request management.
4. Organize pickup and delivery operations.
5. Track tiffin collection and delivery status.
6. Maintain bills, payments and pending balances.
7. Manage customer credits and extra payments.
8. Generate operational and financial reports.
9. Improve food preparation planning and reduce avoidable wastage.
10. Protect customer and business information through role-based access.

## Key Features

### Customer Portal

- Customer registration and login.
- Customer dashboard.
- Profile viewing and editing.
- Assigned meal plan information.
- Daily meal preferences.
- Pause and resume requests.
- Pickup and delivery preferences.
- Tiffin collection and delivery status.
- Bills and payment history.
- Pending balance information.
- Credit and extra-payment history.
- Customer notifications.

### Admin Portal

- Owner and staff dashboards.
- Mess profile and settings management.
- Meal plan creation and management.
- Customer and subscription management.
- Pause request approval and rejection.
- Configurable pause cutoff settings.
- Daily breakfast, lunch and dinner planning.
- Pickup and delivery lists.
- Tiffin collection management.
- Billing and payment recording.
- Customer credit ledger management.
- Operational and financial reports.
- Staff and permission management.
- Platform account administration.
- Audit and activity tracking.

## System Modules

The project is organized around ten core modules.

| No. | Module | Main Functionality |
|---|---|---|
| 1 | User Registration & Authentication | Registration, login, logout and role-based access |
| 2 | Mess & Meal Plan Services | Mess details, meal plans and subscriptions |
| 3 | Mess Pause & Resume | Customer pause requests and approval workflow |
| 4 | Pickup & Delivery Management | Meal fulfilment preferences and operational lists |
| 5 | Daily Meal Planning | Expected meal quantities and preparation planning |
| 6 | Tiffin Collection Tracking | Collection and delivery status management |
| 7 | Billing & Payment Management | Bills, payments and pending balances |
| 8 | User Credit & Extra Payment Tracking | Credit entries and customer balance tracking |
| 9 | Reports & Analytics | Customer, meal, tiffin and financial reports |
| 10 | Admin Management | Staff, permissions, platform accounts and audit records |

## User Roles and Permissions

NityaAahar supports four primary roles.

| Role | Responsibilities |
|---|---|
| CUSTOMER | Manage personal profile, assigned subscription, meal preferences, pause requests, tiffin status, bills and credits |
| MESS_OWNER | Manage their mess, meal plans, customers, subscriptions, staff, payments and reports |
| STAFF | Perform authorized operational activities for their assigned mess |
| SUPER_ADMIN | Manage platform-level accounts, mess accounts and administrative permissions |

Access is controlled on the server according to the authenticated user's role and authorized mess.

## Technology Stack

| Technology | Purpose |
|---|---|
| HTML5 | Web page structure |
| CSS3 | Styling and responsive layouts |
| JavaScript | Client-side interactions |
| Python | Backend programming |
| Django | Web framework, routing, views and sessions |
| MongoDB | Application database |
| PyMongo | MongoDB database operations |
| Git | Version control |
| GitHub | Source code collaboration |

### Why Django and MongoDB?

Django manages application routing, templates, views, middleware and session handling.

MongoDB stores application information in document-based collections. Official PyMongo is used for database connectivity and CRUD operations.

The application uses a repository-based database access approach rather than relying on Django's standard relational ORM for application data.

## System Architecture

The application follows a layered architecture.

```text
             USER / ADMIN
                  |
                  v
             WEB BROWSER
                  |
                  v
          HTML / CSS / JAVASCRIPT
                  |
                  v
             DJANGO ROUTES
                  |
                  v
             DJANGO VIEWS
                  |
                  v
       VALIDATION & AUTHORIZATION
                  |
                  v
          SERVICE / REPOSITORY
                  |
                  v
              PYTHON
                  |
                  v
              PyMongo
                  |
                  v
              MongoDB
```

### Architecture Responsibilities

- **Presentation Layer:** Displays web pages and user interfaces.
- **Routing Layer:** Directs incoming requests to appropriate Django views.
- **Application Layer:** Handles business logic, validation and permissions.
- **Repository Layer:** Performs database operations using PyMongo.
- **Database Layer:** Stores application records in MongoDB collections.

## Database Design

NityaAahar uses MongoDB as its application database.

The planned database design contains the following major collections:

| Collection | Purpose |
|---|---|
| users | Customer, owner, staff and super-admin accounts |
| messes | Mess information and settings |
| meal_plans | Meal plan details |
| subscriptions | Customer subscription information |
| pause_requests | Pause request and approval records |
| daily_service_choices | Customer meal and fulfilment choices |
| meal_plans_daily | Daily expected and actual preparation quantities |
| tiffin_records | Tiffin collection and delivery records |
| invoices | Customer billing records |
| payment_transactions | Payment history |
| credit_ledger | Customer credit and adjustment entries |
| audit_logs | Important system activity records |

### Database Relationships

The database design connects users, messes, meal plans, subscriptions, pause requests, daily meal choices, tiffin records, invoices, payment transactions and credit records.

MongoDB document references are maintained using identifiers such as ObjectId.

### Database Integrity

- Customer records are associated with their authorized mess.
- Meal calculations use eligible active subscriptions and meal selections.
- Approved pauses are excluded from applicable daily meal counts.
- Payment history is preserved.
- Credit changes are maintained as ledger entries.
- Important administrative actions can be recorded in audit logs.

### Entity Relationship Diagram

The finalized NityaAahar ERD represents the major entities, attributes, primary keys, foreign keys and relationships within the system.

**ERD Image:** Add the finalized ERD image here after placing it in the repository.

Example Markdown:

```markdown
![NityaAahar Entity Relationship Diagram](docs/images/nityaahar-erd.png)
```

## Project Structure

The project is organized into separate areas for configuration, shared application logic, database operations and customer-facing functionality.

```text
NityaAahar/
│
├── config/
│   └── Django project configuration
│
├── core/
│   └── Shared application functionality
│
├── database/
│   └── MongoDB connection and database operations
│
├── user_portal/
│   └── Customer portal functionality
│
├── admin_portal/
│   └── Mess administration functionality
│
├── templates/
│   ├── user/
│   └── admin/
│
├── static/
│   ├── css/
│   ├── js/
│   └── images/
│
├── manage.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

This represents the logical application organization; the final integrated repository structure should be checked after both partner branches are combined.

## Installation and Setup

### Prerequisites

Install the following software before setting up the project:

- Python 3.11 or a compatible supported version.
- Django.
- MongoDB Community Server or MongoDB Atlas.
- Official PyMongo.
- Git.
- Visual Studio Code (recommended).

### Step 1: Clone the Repository

```bash
git clone https://github.com/rakhi-tech/NityaAahar.git
cd NityaAahar
```

### Step 2: Create a Virtual Environment

Windows PowerShell:

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

After the integrated project includes its dependency file:

```powershell
pip install -r requirements.txt
```

### Step 4: Configure MongoDB

Start your local MongoDB service or configure a MongoDB Atlas database.

Create the required environment variables using the provided example configuration.

### Step 5: Start the Application

From the directory containing `manage.py`, run:

```powershell
python manage.py runserver
```

Open the local development address displayed in the terminal in your web browser.

## Environment Configuration

Sensitive information must not be stored directly in source code.

The project uses environment variables for configuration.

Example variable names:

```env
DJANGO_SECRET_KEY=replace_with_your_secret
DJANGO_DEBUG=False
ALLOWED_HOSTS=localhost,127.0.0.1
MONGODB_URI=your_mongodb_connection_string
MONGODB_DATABASE=nityaahar
```

**Important:**

- Keep the actual `.env` file private.
- Never commit database passwords or secret keys.
- Use `.env.example` for safe configuration documentation.
- Configure production secrets separately from development settings.

## Running the Application

After installing dependencies, configuring the environment and starting MongoDB:

```powershell
python manage.py check
python manage.py runserver
```

The Django development server will display its local address in the terminal.

## Security

Security is an important part of NityaAahar.

The application architecture includes the following security practices:

- Password hashing using Django password hashers.
- Authentication and session management.
- Server-side role-based authorization.
- Mess-level data access restrictions.
- Customer record ownership checks.
- CSRF protection for state-changing forms.
- Server-side input validation.
- Environment-based secret configuration.
- Protection against unauthorized record access.
- Preservation of payment and credit history.
- Restricted access to customer contact and delivery information.

Frontend restrictions alone are not considered sufficient for security. Authorization must be enforced on the server.

## Testing

The application should be tested across both portals and all supported roles.

Important test scenarios include:

1. Customer registration and login.
2. Valid and invalid authentication attempts.
3. Customer profile access and updates.
4. Subscription and meal preference access.
5. Pause request eligibility and approval.
6. Correct daily meal calculations.
7. Pickup and delivery status management.
8. Tiffin collection tracking.
9. Invoice and payment calculations.
10. Credit ledger calculations.
11. Role and mess ownership restrictions.
12. Unauthorized access prevention.

Run the available automated tests using:

```powershell
python manage.py test
```

Testing results should be recorded after executing the tests in the integrated project environment.

## Screenshots

Screenshots of the application can be added below to demonstrate its interface and functionality.

Recommended screenshots:

- Customer registration and login.
- Customer dashboard.
- Customer profile.
- Assigned meal plan.
- Pause and resume page.
- Pickup and delivery page.
- Tiffin status page.
- Bills and payment history.
- Credit information.
- Admin dashboard.
- Meal plan management.
- Customer and subscription management.
- Daily meal planning.
- Tiffin collection management.
- Reports and analytics.

Add screenshots in the documentation image folder and link them here using Markdown.

## Team Contributions

NityaAahar is developed collaboratively by two project partners.

### Partner A — User Portal

Responsibilities include:

- Customer registration and authentication.
- Customer dashboard.
- Profile management.
- Assigned subscription and meal details.
- Pause and resume requests.
- Pickup and delivery preferences.
- Tiffin status.
- Bills and payment history.
- Credit information.
- Customer-facing notifications.
- Related Django views, templates, validation and PyMongo operations.

### Partner B — Admin Portal

Responsibilities include:

- Mess owner and staff dashboards.
- Mess and meal plan management.
- Customer and subscription management.
- Pause request administration.
- Pickup and delivery management.
- Daily meal planning.
- Tiffin collection management.
- Billing and payment administration.
- Credit ledger management.
- Reports and analytics.
- Staff, permissions and audit management.

Both partners coordinate shared database structures, authentication, application architecture and integration.

## Future Scope

The project can be extended with additional capabilities, including:

- Online payment gateway integration.
- Automated payment reconciliation.
- SMS and email notifications.
- Advanced meal demand forecasting.
- Food wastage analytics.
- Customer feedback and rating management.
- Mobile-friendly progressive application features.
- Advanced report export options.
- Automated operational reminders.

These are potential enhancements and are not assumed to be implemented in the current system.

## Conclusion

NityaAahar provides a centralized approach to managing mess and tiffin service operations.

By bringing customer management, meal planning, subscription handling, pickup and delivery, tiffin tracking, billing, payments and reporting into one platform, the system aims to reduce manual work and improve operational accuracy.

The project demonstrates the practical application of Python, Django, MongoDB and PyMongo in developing a role-based web management system.

---

**Project Name:** NityaAahar – Mess & Tiffin Services Management System

**Project Type:** MCA Academic Project

**Repository:** https://github.com/rakhi-tech/NityaAahar

**Technology:** Python | Django | MongoDB | PyMongo | HTML5 | CSS3 | JavaScript
