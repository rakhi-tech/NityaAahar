
# NityaAahar — MongoDB Database Schema Documentation

## 1. Introduction

This document describes the proposed MongoDB database schema for NityaAahar — Mess and Tiffin Services Management System.

MongoDB is used as the primary application database. The official PyMongo driver is responsible for database connectivity and CRUD operations.

The schema supports customer management, mess administration, subscriptions, meal planning, pause requests, tiffin tracking, billing, payments, credits and audit records.

**Implementation status:** This document describes the agreed database design. Collection names and fields must be compared with the integrated application before being considered fully implemented.

## 2. Database Design Objectives

The database is designed to:

1. Store customer and mess information.
2. Maintain meal plans and subscriptions.
3. Record customer meal preferences.
4. Manage pause and resume requests.
5. Calculate daily meal requirements.
6. Track pickup and delivery choices.
7. Record tiffin collection and delivery status.
8. Maintain invoices and payment transactions.
9. Track additional payments and customer credits.
10. Maintain administrative audit records.
11. Support role-based access.
12. Protect customer and financial information.

## 3. Database Technology

| Component | Technology | Responsibility |
|---|---|---|
| Database | MongoDB | Document storage |
| Python driver | PyMongo | CRUD operations |
| Backend | Django | Application and request handling |
| Identifier | ObjectId | Document identification |
| Data format | BSON | MongoDB document storage |

Django handles application routing, views, templates and sessions. PyMongo handles application database operations.

Django's standard relational ORM is not used as the MongoDB persistence layer.

## 4. Database and Collection Naming

The proposed database contains the following collections:

| No. | Collection | Purpose |
|---:|---|---|
| 1 | users | User accounts and roles |
| 2 | messes | Mess business information |
| 3 | meal_plans | Available meal plans |
| 4 | subscriptions | Customer subscriptions |
| 5 | pause_requests | Pause and resume requests |
| 6 | daily_service_choices | Daily pickup/delivery choices |
| 7 | meal_plans_daily | Daily meal quantity records |
| 8 | tiffin_records | Tiffin collection and delivery |
| 9 | invoices | Customer billing records |
| 10 | payment_transactions | Payment history |
| 11 | credit_ledger | Customer credit entries |
| 12 | audit_logs | Important system activities |

Collection names use lowercase plural naming where applicable.

## 5. Common Document Conventions

### 5.1 Document Identifier

Every collection document should have a MongoDB `_id` field.

The proposed identifier type is ObjectId.

Example:

```json
{
  "_id": "MongoDB ObjectId"
}
```

The value shown is illustrative. Actual MongoDB ObjectId values are generated or validated by the application.

### 5.2 Timestamps

Where applicable, documents should contain:

- `created_at`
- `updated_at`

Dates and timestamps should use consistent timezone-aware handling.

The mess timezone should be considered when calculating service dates and pause eligibility.

### 5.3 References

Related documents use identifier references.

Common references include:

- `user_id`
- `owner_user_id`
- `customer_id`
- `mess_id`
- `subscription_id`
- `meal_plan_id`
- `invoice_id`

References should be validated before database operations.

### 5.4 Amounts

Financial amounts must be validated on the server.

The application should use a consistent monetary representation and avoid relying on untrusted browser-calculated totals.

## 6. Users Collection

**Collection:** `users`

**Purpose:** Stores account information for customers, mess owners, staff and super administrators.

### Proposed fields

| Field | Description |
|---|---|
| `_id` | Unique user identifier |
| `full_name` | User's full name |
| `email` | Normalized email address |
| `phone` | Contact number |
| `password_hash` | Securely hashed password |
| `role` | User role |
| `mess_id` | Associated mess identifier where applicable |
| `is_active` | Account status |
| `created_at` | Account creation time |
| `updated_at` | Last update time |

### Role values

- `CUSTOMER`
- `MESS_OWNER`
- `STAFF`
- `SUPER_ADMIN`

### Example document

```json
{
  "_id": "ObjectId",
  "full_name": "Demo Customer",
  "email": "customer@example.com",
  "phone": "0000000000",
  "password_hash": "hashed-password-placeholder",
  "role": "CUSTOMER",
  "mess_id": "ObjectId",
  "is_active": true,
  "created_at": "UTC datetime",
  "updated_at": "UTC datetime"
}
```

### Rules

- Email addresses should be normalized.
- Email uniqueness should be enforced.
- Passwords must never be stored in plaintext.
- Django password hashers should be used for password hashing and verification.
- Customer identity must be derived from the authenticated session.
- Role changes must be restricted to authorized administrators.

## 7. Messes Collection

**Collection:** `messes`

**Purpose:** Stores mess business details and operational settings.

### Proposed fields

| Field | Description |
|---|---|
| `_id` | Unique mess identifier |
| `name` | Mess name |
| `owner_user_id` | Owner account reference |
| `contact_details` | Contact information |
| `address` | Mess address |
| `timezone` | Mess timezone |
| `pause_cutoff_time` | Configured pause cutoff |
| `is_active` | Mess account status |
| `created_at` | Creation time |
| `updated_at` | Last update time |

### Example document

```json
{
  "_id": "ObjectId",
  "name": "Demo Mess",
  "owner_user_id": "ObjectId",
  "contact_details": {
    "phone": "0000000000",
    "email": "mess@example.com"
  },
  "address": "Demo Address",
  "timezone": "Asia/Kolkata",
  "pause_cutoff_time": "Configured local time",
  "is_active": true,
  "created_at": "UTC datetime",
  "updated_at": "UTC datetime"
}
```

### Rules

- A mess must have an authorized owner.
- A mess owner can manage only their authorized mess records.
- Pause cutoff time is configured by the mess.
- Mess status determines whether its services are active.

## 8. Meal Plans Collection

**Collection:** `meal_plans`

**Purpose:** Stores plans offered by a mess.

### Proposed fields

| Field | Description |
|---|---|
| `_id` | Meal plan identifier |
| `mess_id` | Owning mess reference |
| `name` | Plan name |
| `description` | Plan details |
| `meal_types` | Included meals |
| `price` | Plan price |
| `billing_cycle` | Billing frequency |
| `service_days` | Applicable weekdays |
| `is_active` | Plan availability |
| `created_at` | Creation time |
| `updated_at` | Last update time |

### Meal types

- `BREAKFAST`
- `LUNCH`
- `DINNER`

Plans may include one meal or a combination of meals.

### Example document

```json
{
  "_id": "ObjectId",
  "mess_id": "ObjectId",
  "name": "Monthly Lunch Plan",
  "description": "Demo lunch subscription",
  "meal_types": ["LUNCH"],
  "price": 3000,
  "billing_cycle": "MONTHLY",
  "service_days": [
    "MONDAY",
    "TUESDAY",
    "WEDNESDAY",
    "THURSDAY",
    "FRIDAY",
    "SATURDAY"
  ],
  "is_active": true,
  "created_at": "UTC datetime",
  "updated_at": "UTC datetime"
}
```

### Rules

- A meal plan belongs to a mess.
- Only authorized owners can manage their plans.
- Inactive plans should not be assigned to new subscriptions unless explicitly allowed by an approved business rule.
- Price must be validated on the server.

## 9. Subscriptions Collection

**Collection:** `subscriptions`

**Purpose:** Connects customers with their assigned meal plans.

### Proposed fields

| Field | Description |
|---|---|
| `_id` | Subscription identifier |
| `mess_id` | Mess reference |
| `customer_id` | Customer reference |
| `meal_plan_id` | Meal plan reference |
| `start_date` | Service start date |
| `end_date` | Service end date |
| `status` | Subscription status |
| `meal_preferences` | Customer meal selections |
| `created_at` | Creation time |
| `updated_at` | Last update time |

### Status values

- `ACTIVE`
- `PAUSED`
- `CANCELLED`
- `EXPIRED`

### Example document

```json
{
  "_id": "ObjectId",
  "mess_id": "ObjectId",
  "customer_id": "ObjectId",
  "meal_plan_id": "ObjectId",
  "start_date": "YYYY-MM-DD",
  "end_date": "YYYY-MM-DD",
  "status": "ACTIVE",
  "meal_preferences": [
    "LUNCH",
    "DINNER"
  ],
  "created_at": "UTC datetime",
  "updated_at": "UTC datetime"
}
```

### Rules

- A subscription belongs to a customer and mess.
- The assigned plan must belong to the same mess.
- Service calculations use subscription validity dates.
- Cancelled and expired subscriptions must not be counted as active services.
- Subscription changes should preserve relevant historical information.

## 10. Pause Requests Collection

**Collection:** `pause_requests`

**Purpose:** Records customer requests to temporarily stop meal services.

### Proposed fields

| Field | Description |
|---|---|
| `_id` | Request identifier |
| `mess_id` | Mess reference |
| `customer_id` | Customer reference |
| `subscription_id` | Subscription reference |
| `pause_dates` | Requested service dates |
| `requested_at` | Request timestamp |
| `reason` | Customer reason |
| `status` | Request decision status |
| `reviewed_by` | Reviewing user |
| `reviewed_at` | Review timestamp |
| `decision_note` | Review explanation |

### Status values

- `PENDING`
- `APPROVED`
- `REJECTED`

### Example document

```json
{
  "_id": "ObjectId",
  "mess_id": "ObjectId",
  "customer_id": "ObjectId",
  "subscription_id": "ObjectId",
  "pause_dates": [
    "YYYY-MM-DD"
  ],
  "requested_at": "UTC datetime",
  "reason": "Personal work",
  "status": "PENDING",
  "reviewed_by": null,
  "reviewed_at": null,
  "decision_note": null
}
```

### Rules

- Requests must follow the one-day advance requirement.
- Requests must be submitted before the mess-configured cutoff.
- The cutoff must be evaluated using the mess timezone.
- The owner reviews requests when required.
- Approved pauses are excluded from daily meal calculations.
- Late requests must follow the explicitly configured rejection or owner-review policy.

## 11. Daily Service Choices Collection

**Collection:** `daily_service_choices`

**Purpose:** Stores a customer's fulfilment choice for a particular service date and meal.

### Proposed fields

| Field | Description |
|---|---|
| `_id` | Choice identifier |
| `mess_id` | Mess reference |
| `customer_id` | Customer reference |
| `subscription_id` | Subscription reference |
| `service_date` | Meal service date |
| `meal_type` | Breakfast, lunch or dinner |
| `fulfilment_method` | Pickup or delivery |
| `delivery_address_snapshot` | Address snapshot when required |
| `status` | Service choice status |
| `created_at` | Creation time |
| `updated_at` | Last update time |

### Fulfilment methods

- `PICKUP`
- `DELIVERY`

### Example document

```json
{
  "_id": "ObjectId",
  "mess_id": "ObjectId",
  "customer_id": "ObjectId",
  "subscription_id": "ObjectId",
  "service_date": "YYYY-MM-DD",
  "meal_type": "LUNCH",
  "fulfilment_method": "PICKUP",
  "delivery_address_snapshot": null,
  "status": "PENDING",
  "created_at": "UTC datetime",
  "updated_at": "UTC datetime"
}
```

### Rules

- A customer must have an eligible subscription.
- Pickup and delivery are mutually exclusive for a meal/service slot unless an approved split-order rule exists.
- Delivery address information must be protected.
- Choice records should be scoped to the authorized mess.

## 12. Daily Meal Planning Collection

**Collection:** `meal_plans_daily`

**Purpose:** Stores expected and actual prepared meal quantities for a mess, date and meal type.

### Proposed fields

| Field | Description |
|---|---|
| `_id` | Daily record identifier |
| `mess_id` | Mess reference |
| `service_date` | Service date |
| `meal_type` | Meal type |
| `expected_quantity` | Calculated meal count |
| `actual_prepared_quantity` | Actual prepared count |
| `calculated_at` | Calculation timestamp |
| `calculated_by` | Authorized calculating user |

### Example document

```json
{
  "_id": "ObjectId",
  "mess_id": "ObjectId",
  "service_date": "YYYY-MM-DD",
  "meal_type": "LUNCH",
  "expected_quantity": 45,
  "actual_prepared_quantity": 47,
  "calculated_at": "UTC datetime",
  "calculated_by": "ObjectId"
}
```

### Rules

- Expected quantity is calculated from eligible subscriptions.
- Approved pauses are excluded.
- Meal preferences and plan meal types are considered.
- Actual prepared quantity is recorded separately.
- Expected and actual quantities must not be confused.
- This collection does not require a direct `meal_plan_id` relationship.

## 13. Tiffin Records Collection

**Collection:** `tiffin_records`

**Purpose:** Records collection and delivery progress for customer meals.

### Proposed fields

| Field | Description |
|---|---|
| `_id` | Tiffin record identifier |
| `mess_id` | Mess reference |
| `customer_id` | Customer reference |
| `service_date` | Service date |
| `meal_type` | Meal type |
| `fulfilment_method` | Pickup or delivery |
| `status` | Tiffin status |
| `collected_at` | Collection timestamp |
| `delivered_at` | Delivery timestamp |
| `recorded_by` | Staff or owner reference |

### Possible statuses

- `PENDING`
- `COLLECTED`
- `NOT_REQUIRED`
- `OUT_FOR_DELIVERY`
- `DELIVERED`

### Example document

```json
{
  "_id": "ObjectId",
  "mess_id": "ObjectId",
  "customer_id": "ObjectId",
  "service_date": "YYYY-MM-DD",
  "meal_type": "LUNCH",
  "fulfilment_method": "PICKUP",
  "status": "PENDING",
  "collected_at": null,
  "delivered_at": null,
  "recorded_by": "ObjectId"
}
```

### Rules

- Collection status must be recorded by an authorized user.
- Delivery progress must be handled separately from pickup collection.
- Timestamps should be recorded when the status changes.
- Search and filtering should support service date, meal type and status.

## 14. Invoices Collection

**Collection:** `invoices`

**Purpose:** Stores customer billing documents.

### Proposed fields

| Field | Description |
|---|---|
| `_id` | Invoice identifier |
| `mess_id` | Mess reference |
| `customer_id` | Customer reference |
| `invoice_number` | Unique invoice number |
| `billing_period_start` | Billing start date |
| `billing_period_end` | Billing end date |
| `line_items` | Billing details |
| `total_amount` | Invoice total |
| `amount_paid` | Applied payment amount |
| `balance_due` | Remaining amount |
| `status` | Invoice status |
| `created_at` | Creation timestamp |

### Example document

```json
{
  "_id": "ObjectId",
  "mess_id": "ObjectId",
  "customer_id": "ObjectId",
  "invoice_number": "INV-DEMO-001",
  "billing_period_start": "YYYY-MM-DD",
  "billing_period_end": "YYYY-MM-DD",
  "line_items": [
    {
      "description": "Monthly lunch plan",
      "quantity": 1,
      "amount": 3000
    }
  ],
  "total_amount": 3000,
  "amount_paid": 1000,
  "balance_due": 2000,
  "status": "PARTIALLY_PAID",
  "created_at": "UTC datetime"
}
```

### Rules

- Invoice totals must be calculated and validated on the server.
- Payment history must be preserved separately.
- Balance should reflect valid applied payments and applicable credits.
- Corrections should not silently overwrite previous financial transactions.

## 15. Payment Transactions Collection

**Collection:** `payment_transactions`

**Purpose:** Maintains individual customer payment records.

### Proposed fields

| Field | Description |
|---|---|
| `_id` | Payment identifier |
| `mess_id` | Mess reference |
| `customer_id` | Customer reference |
| `invoice_id` | Invoice reference |
| `amount` | Payment amount |
| `payment_method` | Payment mode |
| `transaction_reference` | Reference when available |
| `payment_date` | Payment date |
| `recorded_by` | Authorized staff or owner |
| `notes` | Additional information |
| `created_at` | Record creation timestamp |

### Possible payment methods

- `CASH`
- `UPI`
- `BANK_TRANSFER`

### Example document

```json
{
  "_id": "ObjectId",
  "mess_id": "ObjectId",
  "customer_id": "ObjectId",
  "invoice_id": "ObjectId",
  "amount": 1000,
  "payment_method": "UPI",
  "transaction_reference": "DEMO-REFERENCE-001",
  "payment_date": "YYYY-MM-DD",
  "recorded_by": "ObjectId",
  "notes": "Demo payment record",
  "created_at": "UTC datetime"
}
```

### Rules

- Payments are recorded by authorized users.
- Duplicate transaction references should be prevented where available.
- Existing payment history must not be overwritten.
- The initial scope may use manually recorded payment information.
- Automatic bank verification must not be assumed.

## 16. Credit Ledger Collection

**Collection:** `credit_ledger`

**Purpose:** Records customer credits, extra payments and credit adjustments.

### Proposed fields

| Field | Description |
|---|---|
| `_id` | Ledger entry identifier |
| `mess_id` | Mess reference |
| `customer_id` | Customer reference |
| `entry_type` | Ledger transaction type |
| `amount` | Transaction amount |
| `reference` | Supporting reference |
| `notes` | Explanation |
| `created_by` | Authorized actor |
| `created_at` | Entry timestamp |

### Entry types

- `CREDIT_ADD`
- `CREDIT_USE`
- `ADJUSTMENT`

### Example document

```json
{
  "_id": "ObjectId",
  "mess_id": "ObjectId",
  "customer_id": "ObjectId",
  "entry_type": "CREDIT_ADD",
  "amount": 500,
  "reference": "DEMO-CREDIT-001",
  "notes": "Extra payment credit",
  "created_by": "ObjectId",
  "created_at": "UTC datetime"
}
```

### Rules

- Every credit operation must create a separate ledger entry.
- Previous ledger entries must remain unchanged.
- Credit balance should be calculated from ledger history.
- Adjustments must include an explanation and authorized actor.

## 17. Audit Logs Collection

**Collection:** `audit_logs`

**Purpose:** Records important administrative, operational and financial activities.

### Proposed fields

| Field | Description |
|---|---|
| `_id` | Audit identifier |
| `mess_id` | Mess reference, nullable for platform events |
| `actor_user_id` | User performing the action |
| `action` | Action performed |
| `entity_type` | Type of affected record |
| `entity_id` | Affected record identifier |
| `details` | Safe additional information |
| `created_at` | Event timestamp |

### Example document

```json
{
  "_id": "ObjectId",
  "mess_id": "ObjectId",
  "actor_user_id": "ObjectId",
  "action": "PAYMENT_RECORDED",
  "entity_type": "payment_transaction",
  "entity_id": "ObjectId",
  "details": {
    "description": "Payment entry created"
  },
  "created_at": "UTC datetime"
}
```

### Rules

- Important financial and administrative activities should be logged.
- Audit records should identify the actor and affected entity.
- Passwords, secrets and sensitive credentials must never be logged.
- Platform-level events may have a null mess reference.

## 18. Collection Relationships

The following relationships describe the proposed logical data model.

| Parent collection | Related collection | Relationship |
|---|---|---|
| users | messes | Owner manages mess |
| messes | meal_plans | One mess has multiple plans |
| users | subscriptions | Customer has subscriptions |
| meal_plans | subscriptions | Plan is assigned to subscriptions |
| subscriptions | pause_requests | Subscription has pause requests |
| subscriptions | daily_service_choices | Subscription has daily choices |
| messes | meal_plans_daily | Mess has daily meal records |
| users | tiffin_records | Customer has tiffin records |
| users | invoices | Customer has invoices |
| invoices | payment_transactions | Invoice has payment records |
| users | credit_ledger | Customer has credit entries |
| users | audit_logs | User can perform audited actions |

These are logical references implemented through MongoDB document fields, not relational foreign-key constraints.
