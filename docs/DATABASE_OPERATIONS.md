# NityaAahar Database Operations

## 1. Introduction

This document describes the operational guidelines for managing the NityaAahar MongoDB database.

It covers database indexes, meal calculations, validation, security, data integrity, backup procedures and schema changes.

The database operations described here represent the intended design of the system. Actual implementation and testing must be verified separately.

## 2. Indexing Strategy

MongoDB indexes improve query performance by reducing the amount of data that must be scanned.

NityaAahar should use indexes for frequently accessed fields such as customer IDs, mess IDs, subscription status and service dates.

### 2.1 Users Collection

Recommended indexes:

- Unique index on normalized email, where email is required.
- Index on role for role-based account filtering.
- Index on mess_id for mess-related user queries.

### 2.2 Messes Collection

Recommended indexes:

- Index on owner_id.
- Index on mess status.
- Index on mess name where name-based searching is required.

### 2.3 Meal Plans Collection

Recommended indexes:

- Index on mess_id.
- Index on mess_id and active status.
- Index on plan name when plan searching is frequently used.

### 2.4 Subscriptions Collection

Recommended indexes:

- Index on customer_id.
- Index on mess_id.
- Index on subscription status.
- Compound index on mess_id, status and service-period dates.

### 2.5 Pause Requests Collection

Recommended indexes:

- Index on customer_id.
- Index on mess_id.
- Index on request status.
- Compound index on mess_id and requested service dates.

### 2.6 Daily Service Choices Collection

Recommended indexes:

- Index on customer_id.
- Index on mess_id.
- Index on service_date.
- Compound index on mess_id, service_date and meal_type.
- Compound index on customer_id and service_date.

### 2.7 Daily Meal Planning Collection

Recommended indexes:

- Compound index on mess_id, service_date and meal_type.
- Index on calculated_at where calculation history is queried.

### 2.8 Tiffin Records Collection

Recommended indexes:

- Index on customer_id.
- Index on mess_id.
- Index on service_date.
- Index on collection status.

### 2.9 Invoices Collection

Recommended indexes:

- Index on customer_id.
- Index on mess_id.
- Index on invoice date.
- Index on invoice status.
- Unique index on invoice number within the appropriate mess scope.

### 2.10 Payment Transactions Collection

Recommended indexes:

- Index on invoice_id.
- Index on customer_id.
- Index on mess_id.
- Index on payment date.
- Unique index on an available transaction reference, scoped appropriately.

### 2.11 Credit Ledger Collection

Recommended indexes:

- Index on customer_id.
- Index on mess_id.
- Index on transaction date.
- Index on reference_id where reference-based searches are required.

### 2.12 Audit Logs Collection

Recommended indexes:

- Index on actor_id.
- Index on mess_id.
- Index on action.
- Index on created_at.

## 3. Meal Calculation and Daily Planning

Daily meal planning is an important operation in NityaAahar.

The system should calculate expected meal quantities using eligible subscriptions and customer meal selections.

### 3.1 Calculation Inputs

The calculation should consider:

- Active subscriptions.
- Subscription start and end dates.
- Selected breakfast, lunch and dinner options.
- Approved pause requests.
- Effective resume dates.
- Service date.
- Pickup or delivery selection.
- Mess-specific service configuration.

### 3.2 Calculation Process

1. Select the required mess.
2. Select the service date.
3. Retrieve active subscriptions applicable to that date.
4. Check each customer's selected meal preferences.
5. Exclude meals covered by approved pauses.
6. Exclude meals before an effective resume date.
7. Group eligible meals by meal type.
8. Calculate pickup and delivery quantities separately.
9. Save the calculated expected quantities.
10. Make the resulting counts available to authorized mess staff.

### 3.3 Important Calculation Rules

- Registered customers must not automatically be counted as daily meal orders.
- Only eligible subscriptions and applicable meal selections should be counted.
- Pending pause requests must not automatically be treated as approved pauses.
- Meals must not be counted before the effective resume date.
- Pickup and delivery must be mutually exclusive for each meal and service slot unless an approved split order is supported.
- Recalculations should not create duplicate daily planning records.

### 3.4 Example

Suppose a mess has the following eligible selections for a service date:

| Meal | Eligible selections |
|---|---:|
| Breakfast | 20 |
| Lunch | 35 |
| Dinner | 25 |

The expected preparation quantities are:

- Breakfast: 20
- Lunch: 35
- Dinner: 25

These figures are illustrative and are not actual project data.

## 4. Pause and Resume Operations

Pause and resume operations affect daily meal calculations.

### 4.1 Pause Request

A customer can request a temporary pause for an applicable subscription.

The request should contain:

- Customer ID.
- Subscription ID.
- Mess ID.
- Pause start date.
- Pause end date.
- Reason.
- Request status.
- Request creation date.

### 4.2 Pause Approval

The mess owner should review the request.

The system must apply the mess-configured cutoff time and the minimum one-day advance requirement.

Late requests should follow the configured policy: rejection or owner review.

A pending request must not reduce the expected meal count.

### 4.3 Resume Operation

A resume operation should specify its effective date.

The system should include eligible meals only from that effective date onward.

Historical service records must remain unchanged when a subscription is resumed.

## 5. Data Validation

Data validation helps prevent invalid and inconsistent information from entering MongoDB.

Validation should be performed on the server side before database operations.

### 5.1 General Validation

- Required fields must not be empty.
- Email addresses should follow a valid format.
- Amounts must be valid numeric values.
- Dates must follow the expected date format.
- ObjectId values must be validated before conversion.
- Status fields must use approved values.
- Text fields should have reasonable length limits.

### 5.2 Subscription Validation

- Customer must exist.
- Mess must exist.
- Selected plan must belong to the specified mess.
- Subscription dates must be valid.
- Subscription status must be recognized.

### 5.3 Meal Selection Validation

- Meal type must be supported.
- Customer must have an eligible subscription.
- Service date must be valid.
- Fulfilment method must be supported.
- Duplicate or conflicting choices must be prevented.

### 5.4 Payment Validation

- Payment amount must be greater than zero.
- Invoice must belong to the correct customer and mess.
- Payment reference should be checked for duplicates.
- Payment method must be recognized.
- Payment history must not be overwritten.

## 6. Database Security

Database security protects customer, mess and financial information.

### 6.1 Authentication

- Users must authenticate before accessing protected operations.
- Passwords must never be stored as plain text.
- Password hashing should use Django's password hashing utilities.
- Authentication sessions must be handled securely.

### 6.2 Authorization

The application must enforce permissions on the server side.

The supported roles are:

- CUSTOMER
- MESS_OWNER
- STAFF
- SUPER_ADMIN

Customers should access only their own authorized records.

Mess owners should access records belonging to their authorized messes.

Staff members should access only the tasks and records permitted by their assigned permissions.

Super administrators should have platform-level permissions according to the application's authorization rules.

### 6.3 Mess Data Isolation

Every mess-related operation should verify the authorized mess scope.

Database queries should include the appropriate mess_id wherever applicable.

Customer identity must be derived from the authenticated session rather than trusting a customer ID supplied by the browser.

### 6.4 Object ID Validation

Before retrieving records using MongoDB ObjectIds:

1. Check that the provided identifier has a valid format.
2. Convert it to an ObjectId only after validation.
3. Check the user's authorization.
4. Query using the required ownership and mess scope.

This helps prevent invalid queries and insecure direct object reference vulnerabilities.

### 6.5 Sensitive Configuration

- MongoDB connection strings must be stored in environment variables.
- Database credentials must not be committed to GitHub.
- The `.env` file must remain excluded from version control.
- Error messages must not expose passwords or connection strings.
- Database access should use appropriate credentials and permissions.

## 7. Data Integrity

Data integrity ensures that stored information remains accurate and consistent.

### 7.1 Object Relationships

MongoDB references should be validated before creating related records.

For example:

- A subscription should reference an existing customer, mess and meal plan.
- A pause request should reference an existing subscription.
- An invoice should reference the appropriate customer and mess.
- A payment transaction should reference the applicable invoice.

### 7.2 Duplicate Prevention

The application should prevent duplicate records where business rules require uniqueness.

Examples include:

- Duplicate email registrations.
- Duplicate payment references.
- Duplicate daily service choices for the same applicable customer, date and meal slot.
- Duplicate invoice numbers within a mess.

Unique indexes should be used where appropriate.

### 7.3 Payment History

Payment records must be preserved.

Corrections should be represented through additional transactions or adjustment records rather than overwriting historical payment transactions.

### 7.4 Credit Ledger

Customer credits and extra payments should be recorded as ledger entries.

Each ledger entry should contain:

- Customer ID.
- Mess ID.
- Amount.
- Entry type.
- Transaction date.
- Reference ID, where applicable.
- Notes.

Ledger entries should be preserved to maintain a traceable financial history.

### 7.5 Audit Logs

Important administrative operations should be recorded.

Audit information may include:

- Actor ID.
- Actor role.
- Mess ID.
- Action performed.
- Affected record ID.
- Timestamp.
- Relevant non-sensitive details.

Passwords, access tokens and database credentials must never be included in audit logs.

## 8. Database Backup and Recovery

Regular database backups help protect application information from accidental deletion, corruption or system failure.

### 8.1 Backup Recommendations

- Schedule backups at appropriate intervals.
- Protect backup files from unauthorized access.
- Store backups separately from the primary database.
- Maintain a suitable backup retention policy.
- Avoid committing database backups to GitHub.

### 8.2 MongoDB Backup

MongoDB Database Tools can be used to create backups.

Example command:

```powershell
mongodump --uri="YOUR_MONGODB_CONNECTION_STRING" --out="mongodb_backup"
```

Use the actual connection string securely from the environment. Never paste credentials into source code or public documentation.

### 8.3 Restore Operation

Example restore command:

```powershell
mongorestore --uri="YOUR_MONGODB_CONNECTION_STRING" mongodb_backup
```

A restore should be tested in a safe environment before being used for production recovery.

### 8.4 Recovery Verification

After restoration:

1. Verify that the database is accessible.
2. Check expected collections.
3. Verify important records.
4. Check indexes.
5. Test application database operations.
6. Confirm that authorized users can access their records.

## 9. Schema Change Management

Database schema changes should be planned and documented.

### 9.1 Before a Schema Change

- Identify the affected collections.
- Identify application modules that use the affected fields.
- Review the effect on both portals.
- Check whether existing documents require updates.
- Plan validation and compatibility changes.

### 9.2 During a Schema Change

- Update the shared database schema documentation.
- Update the corresponding repository or service logic.
- Update server-side validation.
- Update indexes where necessary.
- Maintain compatibility with existing data