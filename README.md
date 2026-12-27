# NityaAahar - Mess & Tiffin Services Management System

## 1. Project Overview

NityaAahar is a web-based Mess & Tiffin Services Management System developed to digitize the daily operations of mess and tiffin businesses.

Many small mess businesses manage customer details, meal requirements, pause requests, pickup and delivery preferences, tiffin collection and payments using notebooks, phone calls and WhatsApp messages.

This system aims to organize these activities in one centralized application, improve record management and support better meal planning.

## 2. Project Objectives

- Digitize customer registration and records.
- Manage meal plans and subscriptions.
- Display daily breakfast, lunch and dinner menus.
- Allow customers to request service pauses and resumes.
- Manage pickup and delivery preferences.
- Display tiffin collection and delivery status.
- Maintain bills, payments and pending balances.
- Track customer credits and extra payments.
- Provide customer notifications.
- Improve data security through authentication and authorization.
- Help reduce avoidable food preparation and wastage.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| HTML5 | Webpage structure |
| CSS3 | Page styling and responsive design |
| JavaScript | Frontend interactions |
| Python | Backend programming |
| Django | Web framework, routing and templates |
| MongoDB | Application database |
| PyMongo | Python connection and database operations |
| Visual Studio Code | Development environment |
| Git and GitHub | Version control and collaboration |

## 4. System Architecture

The application follows this structure:

```text
Browser
   |
   v
HTML, CSS and JavaScript
   |
   v
Django URLs
   |
   v
Django Views
   |
   v
Validation and Authorization
   |
   v
PyMongo Repository Layer
   |
   v
MongoDB Database
```

Django manages URL routing, views, templates and request handling.

PyMongo performs application database operations in MongoDB.

The application does not use Django ORM models for its application data.

## 5. Main User Roles

### CUSTOMER

- Register and log in.
- View dashboard and profile.
- View assigned meal plan.
- View daily meals.
- Request pause and resume.
- Select pickup or delivery.
- View tiffin status.
- View bills and payment history.
- View credit transactions.
- View notifications.

### MESS_OWNER

- Manage mess information.
- Manage meal plans and subscriptions.
- Review customer pause requests.
- Manage daily meal planning.
- Manage pickup and delivery operations.
- Update tiffin collection status.
- Manage bills, payments and credits.
- View operational reports.

### STAFF

- Perform authorized mess operations.
- Manage permitted pickup, delivery and tiffin tasks.
- Assist with billing and customer services according to permissions.

### SUPER_ADMIN

- Manage platform-level accounts and mess information.
- Manage platform access and permissions.

## 6. User Portal Modules

The User Portal is developed by Partner A.

### 1. Registration and Login

Customers can create accounts using their personal details and a valid mess code. Passwords are stored using secure password hashing.

### 2. Customer Dashboard

Displays customer information and links to the available User Portal modules.

### 3. My Profile

Allows customers to view and update their profile information.

### 4. My Meal Plan

Displays the customer's assigned plan, price, included meals and subscription validity.

### 5. Daily Meals

Displays the daily menu published by the mess.

### 6. Pause and Resume

Allows customers to submit pause and resume requests and view their request history.

### 7. Pickup and Delivery

Allows customers to select pickup or delivery for eligible meals and service dates.

### 8. Tiffin Status

Displays tiffin collection and delivery information recorded by the mess.

### 9. Bills and Payments

Displays customer bills, payment history and pending balances.

### 10. Credits

Displays customer credit transactions and calculated credit balance.

### 11. Notifications

Displays customer notifications and unread notification information.

## 7. Admin Portal Modules

The Admin Portal is Partner B's responsibility.

Its planned modules include:

- Admin dashboard.
- Mess and meal plan management.
- Customer and subscription management.
- Pause request approval.
- Daily meal planning.
- Pickup and delivery management.
- Tiffin collection management.
- Billing and payment management.
- Credit management.
- Reports and analytics.
- Staff and account management.

Admin functionality must be verified separately before being declared complete.

## 8. MongoDB Database

The application uses MongoDB with PyMongo.

Main collections include:

- users
- messes
- plans
- subscriptions
- meal_preferences
- pause_requests
- service_preferences
- tiffin_records
- bills
- payments
- credit_transactions
- notifications
- daily_menus

Mess-related records contain a mess reference so that data can be scoped to the correct mess.

Customer records are retrieved using the authenticated customer's identity and authorized mess reference.

## 9. Security Features

- Password hashing using Django password hashers.
- Customer login protection.
- Server-side role and account-status checks.
- Mess ownership checks.
- Customer-specific database queries.
- Input validation.
- CSRF protection for state-changing forms.
- Environment variables for application secrets and database configuration.
- Duplicate record prevention using MongoDB indexes where configured.

Security settings and session handling require further production review before deployment.

## 10. Project Folder Structure

```text
NityaAahar/
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── env_loader.py
│   ├── asgi.py
│   └── wsgi.py
│
├── core/
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── tests.py
│   └── views.py
│
├── database/
│   ├── mongo.py
│   ├── user_repository.py
│   ├── indexes.py
│   ├── migrate_local_to_atlas.py
│   └── USER_DATABASE_SCHEMA.md
│
├── user_portal/
│   ├── decorators.py
│   ├── urls.py
│   ├── views.py
│   ├── models.py
│   ├── tests.py
│   └── apps.py
│
├── templates/
│   ├── base/
│   │   └── base.html
│   └── user/
│       ├── home.html
│       ├── dashboard.html
│       ├── login.html
│       ├── register.html
│       ├── profile.html
│       ├── edit_profile.html
│       ├── meal_plan.html
│       ├── daily_meals.html
│       ├── pause_resume.html
│       ├── pickup_delivery.html
│       ├── tiffin_status.html
│       ├── bills_payments.html
│       ├── credits.html
│       └── notifications.html
│
├── static/
│   ├── css/
│   │   ├── layout.css
│   │   ├── style.css
│   │   └── user.css
│   ├── js/
│   │   ├── main.js
│   │   └── user.js
│   └── images/
│       └── hero-thali.png
│
├── .env.example
├── .gitignore
├── manage.py
├── requirements.txt
└── README.md
```

The actual project folder structure may contain additional files as development continues.

## 11. Installation and Setup

### Requirements

- Python
- Django
- MongoDB Server
- PyMongo
- Visual Studio Code

### Step 1: Open the project folder

```powershell
cd D:\NityaAahar
```

### Step 2: Activate the virtual environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 3: Install dependencies

```powershell
pip install -r requirements.txt
```

### Step 4: Configure environment variables

Copy `.env.example` to `.env` and configure:

- DJANGO_SECRET_KEY
- DJANGO_DEBUG
- ALLOWED_HOSTS
- MONGODB_URI
- MONGODB_DATABASE

Use your own local or approved MongoDB connection settings.

Never upload `.env` or database credentials to GitHub.

### Step 5: Start MongoDB

Make sure the MongoDB service is running and the configured connection is available.

### Step 6: Start the Django development server

```powershell
python manage.py runserver
```

### Step 7: Open the application

```text
http://127.0.0.1:8000/
```

## 12. Testing

The User Portal has undergone development and browser testing for:

- Customer registration and validation.
- Login and logout.
- Protected customer pages.
- Profile updates.
- Customer data isolation.
- Meal plan display.
- Daily menu empty state.
- Pause and resume validation.
- Pickup and delivery preferences.
- Tiffin status display.
- Bills and payment history.
- Credit balance display.
- Notification display.
- Responsive navigation.

The Django system check has also been run successfully during development.

Admin-side, cross-portal and final production security testing must be verified separately.

## 13. Current Development Status

### Partner A – User Portal

- Main customer pages implemented.
- MongoDB integration implemented for the customer-facing modules.
- Main browser workflows tested.
- Responsive navigation tested.
- Further integration and production security review remain necessary.

### Partner B – Admin Portal

- Separate development responsibility.
- Completion must be confirmed through actual implementation and testing.

Overall project completion depends on integration and testing of both portals.

## 14. Future Enhancements

- Complete Admin Portal integration.
- Notification creation and read-status management.
- Improved server-side session management.
- Additional operational reports.
- Automated backup and recovery.
- Production deployment with HTTPS.
- Additional security and performance testing.

## 15. Project Scope Limitations

The current project does not claim:

- Automatic UPI or bank payment verification.
- GPS-based live delivery tracking.
- AI-based food demand forecasting.
- Native Android or iOS applications.
- Automatic WhatsApp or SMS notifications.

These may be considered future enhancements.

## 16. Conclusion

NityaAahar aims to provide a simple and organized digital solution for mess and tiffin service management.

It reduces dependence on manual records and helps customers and mess operators manage meal services, subscriptions, pause requests, tiffin status and financial records more efficiently.

The project demonstrates the use of Python, Django, MongoDB and PyMongo to develop a web-based management application.