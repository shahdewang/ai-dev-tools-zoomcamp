# Django Installation Guide

This document outlines the steps taken to install Django for the m1-todo-app project.

## Prerequisites

- Python 3.14 (installed via Homebrew)
- pip (Python package manager)

## Installation Steps

### 1. Create Virtual Environment

Create a virtual environment to isolate project dependencies:

```bash
cd /Users/devangs/Junkyard/datatalks-courses/ai-dev-tools-zoomcamp/m1-todo-app
python3 -m venv venv
```

This creates a `venv/` directory containing:
- Python interpreter
- pip package manager
- Isolated package installation location

### 2. Activate Virtual Environment

Activate the virtual environment:

```bash
source venv/bin/activate
```

You should see `(venv)` prefix in your terminal prompt indicating the virtual environment is active.

### 3. Install Django

With the virtual environment activated, install Django:

```bash
pip install django
```

This installs:
- **Django 5.2.8** - The web framework
- **asgiref 3.11.0** - ASGI (Asynchronous Server Gateway Interface) support
- **sqlparse 0.5.3** - SQL parsing library

### 4. Create Requirements File

Document the dependencies in `requirements.txt`:

```bash
echo "Django>=5.2.8" > requirements.txt
```

## Verification

Verify Django is installed correctly:

```bash
source venv/bin/activate
django-admin --version
```

Expected output: `5.2.8`

## Next Steps

To create a Django project, run:

```bash
source venv/bin/activate
django-admin startproject <project_name> .
```

Common project names:
- `todoproject` - Descriptive name
- `config` - Generic configuration name
- `core` - Core application name

## Project Structure

After installation, the directory structure is:

```
m1-todo-app/
├── venv/                 # Virtual environment
│   ├── bin/             # Executables (django-admin, pip, python)
│   ├── include/         # C headers
│   ├── lib/             # Python packages
│   └── pyvenv.cfg       # Virtual environment config
└── requirements.txt     # Project dependencies
```

## Deactivating Virtual Environment

When done working on the project:

```bash
deactivate
```

## Troubleshooting

### Permission Errors

If you encounter permission errors during installation:
- Ensure you're using a virtual environment (not system Python)
- Run commands with appropriate permissions if needed

### Package Not Found

If Django package cannot be found:
- Check your internet connection
- Verify pip is up to date: `pip install --upgrade pip`
- Try using a different PyPI mirror if behind a corporate firewall

