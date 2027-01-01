# NityaAahar — Installation and Setup Guide
## 1. Purpose
This document explains how to prepare a development environment for NityaAahar, configure its dependencies, connect MongoDB and run the Django application.

It is intended for developers, project partners, evaluators and students who need to understand the setup process.

> **Setup status:** This guide describes the intended development setup.
> The required application files, dependency configuration and environment
> variable names must be verified against the integrated project before
> following the application-specific commands.
## 2. Project Overview

NityaAahar is a Mess and Tiffin Services Management System.
The application aims to digitize common mess operations, including:

- Customer registration and account management.
- Meal plan and subscription management.
- Breakfast, lunch and dinner planning.
- Pause and resume requests.
- Pickup and delivery tracking.
- Tiffin collection management.
- Billing and payment history.
- Credit and pending balance management.
- Administrative reports.

The system uses Django for web application functionality and MongoDB for application data storage.
## 3. Technology Requirements

The project uses the following technologies:

| Technology | Purpose |
|---|---|
| Python | Backend programming language |
| Django | Web framework |
| MongoDB | Application database |
| PyMongo | MongoDB connectivity and CRUD operations |
| HTML5 | Web page structure |
| CSS | Interface styling |
| JavaScript | Browser-side interactions |
| Git | Version control |
| GitHub | Repository hosting and collaboration |
| Visual Studio Code | Development editor |

Use compatible versions of these technologies as specified by the project's verified dependency configuration.
## 4. Hardware Requirements
A development computer should have:

- A modern 64-bit processor.
- At least 4 GB RAM; 8 GB or more is recommended.
- Sufficient free disk space for Python, dependencies and MongoDB tools.
- A stable internet connection for downloading dependencies and accessing MongoDB Atlas when used.

These are general development recommendations, not strict application runtime limits.
## 5. Software Requirements

Install the following software:

1. Python.
2. Visual Studio Code or another suitable editor.
3. Git.
4. MongoDB Server or access to a MongoDB Atlas deployment.
5. MongoDB Shell when local database inspection is required.

The Python installation should include access to the Python launcher or executable from PowerShell.
## 6. Downloading the Repository

Open PowerShell and move to the directory where the project should be stored.

Clone the repository:

```powershell
git clone https://github.com/rakhi-tech/NityaAahar.git
```

Move into the project directory:

```powershell
cd NityaAahar
```

Check the repository status:

```powershell
git status
```

List the available branches:

```powershell
git branch -a
```

The repository uses separate development branches for the two partner workstreams.
## 7. Opening the Project

Open the project in Visual Studio Code:

```powershell
code .
```

The Explorer panel displays the project files and directories.

Before modifying files, confirm the active Git branch using:

```powershell
git branch --show-current
```

Developers should work on their assigned branch and coordinate changes to shared files.
## 8. Creating a Python Virtual Environment

A virtual environment isolates project dependencies from other Python projects.

From the project root, create a virtual environment:

```powershell
python -m venv .venv
```

Activate it in PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

After activation, PowerShell should display the environment name in the prompt.

Example:

```text
(.venv) PS D:\NityaAahar>
```

If PowerShell blocks script execution, use an approved execution policy for the current user or follow the organization's system policy. Do not disable security controls unnecessarily.

To leave the environment:

```powershell
deactivate
```

## 9. Verifying Python

Check the installed Python version:

```powershell
python --version
```

Check which Python executable is active:

```powershell
where.exe python
```

The active executable should point to the project's virtual environment after activation.
## 10. Installing Dependencies

Activate the virtual environment before installing project packages.

If the integrated project contains a verified `requirements.txt`, install the dependencies:

```powershell
python -m pip install -r requirements.txt
```

If the file is not present, do not invent or install an unverified dependency list. Ask the project maintainers for the approved dependency configuration.

Verify the installed packages:

```powershell
python -m pip list
```

Check Django:

```powershell
python -m django --version
```

Check PyMongo:

```powershell
python -m pip show pymongo
```

Only the approved project stack and dependencies should be installed.
## 11. MongoDB Configuration

NityaAahar uses MongoDB as its application database.

MongoDB may be provided through:

- A local MongoDB Server installation.
- A configured MongoDB Atlas deployment.

The database connection must be configured using environment variables.

Never place database credentials directly in source code or commit them to GitHub.
## 12. Environment Variables

The application may require the following configuration values:

```text
DJANGO_SECRET_KEY=
DJANGO_DEBUG=
ALLOWED_HOSTS=
MONGODB_URI=
MONGODB_DATABASE=
```
The exact variable names must match the integrated Django settings and configuration loader.

Create a local `.env` file only after checking the project's approved environment configuration.

A `.env.example` file should contain variable names and safe placeholder values only.

Never publish real passwords, API keys, database connection strings or secret keys.
## 13. MongoDB Atlas Setup

If MongoDB Atlas is used:

1. Sign in to the MongoDB Atlas account.
2. Select the project containing the database deployment.
3. Verify that the deployment is available.
4. Create or select an authorized database user.
5. Configure network access for the development environment.
6. Obtain the application connection string.
7. Store the connection string securely in the local environment configuration.
8. Confirm that the database name matches the application settings.

Network access should be restricted to trusted addresses where practical.

Do not publish screenshots containing credentials or connection strings.
## 14. MongoDB Connection Verification

A successful application connection should be verified with a real database ping.

The database utility should create a MongoDB client using the configured connection string.

A representative verification operation is:

```python
client.admin.command("ping")
```

A successful response contains:

```python
{"ok": 1.0}
```

The actual application should use its shared database connection utility rather than creating unrelated clients throughout the project.

If the ping fails, check:

- The connection string.
- Network access configuration.
- Database user credentials.
- MongoDB deployment availability.
- DNS and internet connectivity.
- Environment variable loading.

Never display secret connection information in error messages.
## 15. Django Project Configuration

Django is responsible for the web application framework features.
These include:

- URL routing.
- Request and response handling.
- Views.
- Template rendering.
- Middleware.
- Sessions.
- CSRF protection.
- Application configuration.
MongoDB CRUD operations are handled through PyMongo repositories and services.

Django's standard ORM is relational and should not be treated as the application's MongoDB persistence layer.

The integrated project must avoid silently depending on SQLite for application records or Django ORM authentication tables.
## 16. Running Django Checks
After dependencies and environment configuration are ready, run:

```powershell
python manage.py check
```

This command checks Django configuration for common problems.

A successful result reports that no issues were identified.

This check does not prove that MongoDB connectivity or all application features work.
## 17. Starting the Development Server

From the directory containing `manage.py`, start Django:

```powershell
python manage.py runserver
```

The development server normally becomes available at:

```text
http://127.0.0.1:8000/
```

Open the address in a browser.

Use the actual project URL configuration to identify the correct home page and portal routes.

Stop the server with:

```text
CTRL + C
```

The Django development server is intended for development and testing, not public production hosting.
## 18. Checking Application Pages

After the server starts, verify the routes that are implemented in the integrated application.

Typical areas include:

- Public landing page.
- Customer registration and login.
- Customer dashboard.
- Customer profile.
- Subscription and meal preferences.
- Pause and resume requests.
- Pickup and delivery information.
- Tiffin status.
- Bills and payments.
- Credits and notifications.
- Mess owner dashboard.
- Staff and operational management.
- Reports.

A page should only be considered implemented when its route, template and required backend behavior have been verified.
## 19. Working with Static Files

The frontend uses Django templates and static resources.

Static resources include:

- CSS stylesheets.
- JavaScript files.
- Images and icons.

The application should use Django's static-file configuration and template static tag.

Example:

```django
{% load static %}
<link rel="stylesheet" href="{% static 'css/style.css' %}">
```

Keep reusable styles in external CSS files rather than duplicating large inline style blocks.

Keep browser-side behavior in external JavaScript files.

## 20. Working with Templates

Django templates provide reusable page layouts.

Common template elements include:

- Base layout.
- Navigation bar.
- Sidebar.
- Footer.
- Dashboard sections.
- Forms.
- Tables.
- Alert messages.

Use template inheritance to reduce duplication.

A page should extend the appropriate shared base template when that template is available in the integrated project.

## 21. MongoDB Repository Layer

The repository layer separates database access from Django views.

A typical request flow is:

1. The browser submits a request.
2. Django routes it to the appropriate view.
3. The view validates the request.
4. The application checks authorization.
5. A service applies business rules.
6. A repository performs the database operation through PyMongo.
7. The result is returned to the view.
8. Django renders a response.

This separation makes the application easier to maintain and test.

## 22. Development Branches

The project uses separate branches for partner work.

- `main`: stable project branch and agreed documentation.
- `develop`: Partner A's User Portal development.
- `admin-side`: Partner B's Admin Portal development.

Before working, verify the current branch.

Do not commit application changes to another partner's branch.

Shared changes should be discussed before integration.

## 23. Git Safety

Before changing files, inspect the working tree:

```powershell
git status
```

Review the changed files before staging.

Stage only intended files:

```powershell
git add docs/ARCHITECTURE.md
```

Use a descriptive commit message:

```powershell
git commit -m "Add architecture documentation"
```

Push only the intended branch:

```powershell
git push origin main
```

Never commit local credentials, virtual environments, database backups or temporary files.

Do not use broad staging commands when unrelated changes are present.

## 24. Common Setup Problems

### Python command not found

Verify Python installation and PATH configuration.

### Virtual environment activation fails

Check the virtual environment directory and PowerShell execution policy.

### Django module not found

Activate the virtual environment and install the approved dependencies.

### MongoDB connection refused

Check whether the local server is running or whether the Atlas deployment is reachable.

### Authentication failure

Verify the database user and environment configuration without printing secrets.

### Django configuration error

Run:

```powershell
python manage.py check
```

Read the traceback and inspect the specific setting or import mentioned.

### Template not found

Verify the template directory, file name, application template settings and render path.

### Static files not loading

Check `STATIC_URL`, static directory configuration and the template static tag.

### Port already in use

Stop the other process using the development port or select another available development port.

## 25. Development Verification Checklist

Use this checklist after completing the setup:

- [ ] Repository cloned successfully.
- [ ] Correct Git branch selected.
- [ ] Virtual environment created.
- [ ] Virtual environment activated.
- [ ] Python version verified.
- [ ] Approved dependencies installed.
- [ ] Environment variables configured locally.
- [ ] MongoDB connection ping successful.
- [ ] Django system check successful.
- [ ] Development server starts.
- [ ] Application home page responds.
- [ ] Relevant static files load.
- [ ] No secret values are committed.

## 26. Security and Data Protection

Development environments should use fictional demonstration records.

Do not upload real customer names, phone numbers, payment records or passwords to public repositories.

Use separate credentials for development and production.

Restrict access to database deployments.

Ensure that protected application routes enforce authentication and authorization on the server.

## 27. Production Considerations

The Django development server should not be used as a production server.

Before deployment, the maintainers must review:

- Secret key management.
- Debug mode.
- Allowed hosts.
- HTTPS configuration.
- Database network restrictions.
- Logging.
- Error handling.
- Backup and recovery.
- Access control.
- Dependency versions.
- Production hosting configuration.

Production deployment is a separate activity from local development setup.

## 28. Partner Collaboration

Both partners should maintain a consistent development environment.

Shared contracts should define:

- Database collection names.
- Field names.
- Session structure.
- Role values.
- Permission rules.
- URL conventions.
- Common template structure.
- Response and error conventions.

Changes to shared components should be communicated before integration.

## 29. Troubleshooting Process

When a setup problem occurs:

1. Read the complete error message.
2. Identify the command that failed.
3. Check the current working directory.
4. Check the active virtual environment.
5. Verify the relevant file exists.
6. Inspect configuration without exposing secrets.
7. Make the smallest required correction.
8. Repeat the failed verification command.

Avoid changing multiple unrelated files to fix one setup issue.

## 30. Completion Criteria

The development environment can be considered prepared when:

- Python is available.
- The virtual environment works.
- Approved dependencies are installed.
- Environment configuration is valid.
- MongoDB responds to a real ping.
- Django system checks pass.
- The development server starts.
- The implemented application routes can be accessed.

Feature-level and security-level testing must be performed separately.

## 31. Conclusion

This guide provides a consistent setup process for developers working on NityaAahar.

Following the documented steps helps both partners prepare their environments, connect to MongoDB, run Django and work within the shared project architecture.

The guide should be updated whenever the verified project setup, dependency configuration or development workflow changes.
