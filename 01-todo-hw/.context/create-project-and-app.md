# Creating Django Project and App

This document outlines the steps to create a Django project and app in the m1-todo-app directory.

## Prerequisites

- Django installed in virtual environment (see `install-django.md`)
- Virtual environment activated or accessible via `venv/bin/python`

## Step 1: Create Django Project

Create the Django project structure in the current directory:

```bash
cd /Users/devangs/Junkyard/datatalks-courses/ai-dev-tools-zoomcamp/m1-todo-app
source venv/bin/activate
django-admin startproject config .
```

**Note:** The `.` at the end creates the project in the current directory instead of creating a new subdirectory.

### Project Structure Created

```
m1-todo-app/
├── config/
│   ├── __init__.py       # Python package marker
│   ├── asgi.py          # ASGI configuration for async support
│   ├── settings.py      # Main project settings
│   ├── urls.py          # Root URL configuration
│   └── wsgi.py          # WSGI configuration for deployment
└── manage.py            # Command-line utility for Django
```

### Key Files Explained

- **settings.py**: Contains all project settings (database, installed apps, middleware, etc.)
- **urls.py**: Maps URLs to views (URL routing)
- **wsgi.py**: Entry point for WSGI-compatible web servers
- **asgi.py**: Entry point for ASGI-compatible web servers (async support)
- **manage.py**: Django's command-line utility for administrative tasks

## Step 2: Create Django App

Create the `todos` app for todo functionality:

```bash
cd /Users/devangs/Junkyard/datatalks-courses/ai-dev-tools-zoomcamp/m1-todo-app
source venv/bin/activate
python manage.py startapp todos
```

**Alternative** (if virtual environment is not activated):
```bash
venv/bin/python manage.py startapp todos
```

### App Structure Created

```
todos/
├── __init__.py          # Python package marker
├── admin.py            # Admin panel configuration
├── apps.py             # App configuration
├── migrations/         # Database migrations directory
│   └── __init__.py
├── models.py           # Database models (ORM)
├── tests.py            # Test cases
└── views.py            # View functions/classes
```

### Key Files Explained

- **models.py**: Define database models (tables, fields, relationships)
- **views.py**: Handle HTTP requests and return responses
- **admin.py**: Register models for Django admin interface
- **apps.py**: App configuration and metadata
- **tests.py**: Write unit tests for the app
- **migrations/**: Directory for database schema changes

## Step 3: Verify Project Setup

Check if the project is properly configured:

```bash
python manage.py check
```

Expected output:
```
System check identified no issues (0 silenced).
```

## Step 4: Register the App

To use the `todos` app, add it to `INSTALLED_APPS` in `config/settings.py`:

```python
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'todos',  # Add this line
]
```

## Final Project Structure

```
m1-todo-app/
├── config/              # Project configuration
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── todos/               # Todo app
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── migrations/
│   │   └── __init__.py
│   ├── models.py
│   ├── tests.py
│   └── views.py
├── venv/                # Virtual environment
├── manage.py            # Django management script
└── requirements.txt     # Project dependencies
```

## Next Steps

1. Register the `todos` app in `settings.py`
2. Create models for todo items in `todos/models.py`
3. Run migrations to create database tables
4. Create views to handle todo operations
5. Configure URLs for the app
6. Create templates for the UI
7. Run the development server

## Common Commands

```bash
# Run development server
python manage.py runserver

# Create migrations (after model changes)
python manage.py makemigrations

# Apply migrations to database
python manage.py migrate

# Create superuser for admin panel
python manage.py createsuperuser

# Start Django shell
python manage.py shell

# Run tests
python manage.py test

# Check for issues
python manage.py check
```

## Naming Conventions

- **Project name**: `config` - Contains project-wide settings
- **App name**: `todos` - Plural form, describes functionality
- Keep app names lowercase and use underscores for multi-word names

## Best Practices

1. Always use virtual environments
2. Keep apps small and focused on single functionality
3. One app per major feature
4. Name apps as plural nouns (e.g., `todos`, `users`, `posts`)
5. Register apps in `INSTALLED_APPS` immediately after creation

