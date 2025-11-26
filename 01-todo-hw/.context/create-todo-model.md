# Creating the TODO Model

This document outlines the steps taken to create the TODO model for the Django application.

## Overview

The TODO model represents a task item with a description, completion status, optional completion date, and automatic timestamp tracking.

## Step 1: Define the Model

Created the `Todo` model in `todos/models.py` with the following fields:

### Model Fields

| Field | Type | Description | Constraints |
|-------|------|-------------|-------------|
| `description` | TextField | Description of the TODO item | Required |
| `completed_date` | DateField | Date when the TODO was completed | Optional (null=True, blank=True) |
| `is_done` | BooleanField | Completion status flag | Default: False |
| `created_at` | DateTimeField | Timestamp when TODO was created | Auto-generated (auto_now_add=True) |
| `updated_at` | DateTimeField | Timestamp when TODO was last updated | Auto-updated (auto_now=True) |

### Model Methods

- **`__str__()`**: Returns a formatted string representation with:
  - Status icon: ✓ (done) or ○ (not done)
  - Truncated description (max 50 characters with ellipsis)

### Meta Configuration

- **`ordering`**: Orders by `-created_at` (newest first)
- **`verbose_name`**: "TODO"
- **`verbose_name_plural`**: "TODOs"

### Implementation Code

```python
from django.db import models


class Todo(models.Model):
    """Model representing a TODO item."""
    
    description = models.TextField(
        help_text="Description of the TODO item"
    )
    completed_date = models.DateField(
        null=True,
        blank=True,
        help_text="Date when the TODO was completed"
    )
    is_done = models.BooleanField(
        default=False,
        help_text="Indicates whether the TODO is completed"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Timestamp when the TODO was created"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Timestamp when the TODO was last updated"
    )
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "TODO"
        verbose_name_plural = "TODOs"
    
    def __str__(self):
        """Return a string representation of the TODO."""
        status = "✓" if self.is_done else "○"
        description_preview = self.description[:50]
        if len(self.description) > 50:
            description_preview += "..."
        return f"{status} {description_preview}"
```

## Step 2: Register Model in Admin Interface

Created admin configuration in `todos/admin.py` to enable TODO management through Django's admin panel.

### Admin Features

1. **List Display**
   - Description preview (truncated to 50 characters)
   - Completion status (is_done)
   - Completion date
   - Creation timestamp
   - Last update timestamp

2. **List Filters**
   - Completion status (is_done)
   - Completion date
   - Creation date

3. **Search Functionality**
   - Search through TODO descriptions

4. **Date Hierarchy**
   - Navigate TODOs by creation date

5. **Fieldsets**
   - TODO Information section (description, is_done)
   - Dates section (completed_date)
   - Metadata section (created_at, updated_at) - collapsible

6. **Readonly Fields**
   - `created_at` and `updated_at` are protected from manual editing

### Implementation Code

```python
from django.contrib import admin
from .models import Todo


@admin.register(Todo)
class TodoAdmin(admin.ModelAdmin):
    """Admin interface for Todo model."""
    
    list_display = ('description_preview', 'is_done', 'completed_date', 'created_at', 'updated_at')
    list_filter = ('is_done', 'completed_date', 'created_at')
    search_fields = ('description',)
    date_hierarchy = 'created_at'
    ordering = ('-created_at',)
    
    fieldsets = (
        ('TODO Information', {
            'fields': ('description', 'is_done')
        }),
        ('Dates', {
            'fields': ('completed_date',)
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ('created_at', 'updated_at')
    
    def description_preview(self, obj):
        """Return a shortened description for list display."""
        if len(obj.description) > 50:
            return obj.description[:50] + "..."
        return obj.description
    description_preview.short_description = 'Description'
```

## Step 3: Create Database Migrations

Generate migration files to create the database table structure.

### Command

```bash
cd /Users/devangs/Junkyard/datatalks-courses/ai-dev-tools-zoomcamp/m1-todo-app
source venv/bin/activate
python manage.py makemigrations
```

### Output

```
Migrations for 'todos':
  todos/migrations/0001_initial.py
    + Create model Todo
```

### Migration File

Django automatically created `todos/migrations/0001_initial.py` containing:
- Table creation instructions
- Field definitions
- Indexes and constraints

## Step 4: Apply Migrations

Apply the migrations to create the actual database table.

### Command

```bash
python manage.py migrate
```

### Output

```
Operations to perform:
  Apply all migrations: admin, auth, contenttypes, sessions, todos
Running migrations:
  Applying contenttypes.0001_initial... OK
  Applying auth.0001_initial... OK
  Applying admin.0001_initial... OK
  Applying admin.0002_logentry_remove_auto_add... OK
  Applying admin.0003_logentry_add_action_flag_choices... OK
  Applying contenttypes.0002_remove_content_type_name... OK
  Applying auth.0002_alter_permission_name_max_length... OK
  Applying auth.0003_alter_user_email_max_length... OK
  Applying auth.0004_alter_user_username_opts... OK
  Applying auth.0005_alter_user_last_login_null... OK
  Applying auth.0006_require_contenttypes_0002... OK
  Applying auth.0007_alter_validators_add_error_messages... OK
  Applying auth.0008_alter_user_username_max_length... OK
  Applying auth.0009_alter_user_last_name_max_length... OK
  Applying auth.0010_alter_group_name_max_length... OK
  Applying auth.0011_update_proxy_permissions... OK
  Applying auth.0012_alter_user_first_name_max_length... OK
  Applying sessions.0001_initial... OK
  Applying todos.0001_initial... OK
```

### Database Changes

- Created `todos_todo` table in SQLite database (`db.sqlite3`)
- Applied Django's default migrations for admin, auth, contenttypes, and sessions

## Step 5: Verify Setup

Verify that the project configuration has no issues.

### Command

```bash
python manage.py check
```

### Output

```
System check identified no issues (0 silenced).
```

## Database Schema

The `todos_todo` table structure:

```sql
CREATE TABLE todos_todo (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    description TEXT NOT NULL,
    completed_date DATE NULL,
    is_done BOOLEAN NOT NULL DEFAULT 0,
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL
);
```

## Testing the Model

### Using Django Shell

```bash
python manage.py shell
```

```python
from todos.models import Todo
from datetime import date

# Create a new TODO
todo = Todo.objects.create(
    description="Complete Django tutorial"
)

# Mark TODO as done
todo.is_done = True
todo.completed_date = date.today()
todo.save()

# Query TODOs
all_todos = Todo.objects.all()
done_todos = Todo.objects.filter(is_done=True)
pending_todos = Todo.objects.filter(is_done=False)
```

### Using Django Admin

1. Create a superuser:
   ```bash
   python manage.py createsuperuser
   ```

2. Start the development server:
   ```bash
   python manage.py runserver
   ```

3. Navigate to: `http://127.0.0.1:8000/admin/`

4. Log in with superuser credentials

5. Click on "TODOs" to manage TODO items

## Files Created/Modified

### Created Files
- `todos/migrations/0001_initial.py` - Initial migration file
- `todos/migrations/__init__.py` - Migration package marker
- `db.sqlite3` - SQLite database file (auto-generated)

### Modified Files
- `todos/models.py` - Added Todo model
- `todos/admin.py` - Registered Todo model in admin

## Model Design Decisions

1. **TextField vs CharField for description**
   - Used `TextField` to allow longer descriptions without length limits
   - More flexible for detailed TODO items

2. **Optional completed_date**
   - Set as optional (`null=True, blank=True`) since TODOs start incomplete
   - Allows tracking when items were finished

3. **Separate is_done flag**
   - Boolean field for quick status checks
   - More efficient than checking if `completed_date` is null

4. **Automatic timestamps**
   - `created_at`: Never changes, tracks creation time
   - `updated_at`: Auto-updates on every save
   - Provides audit trail for TODO changes

5. **Default ordering**
   - Newest first (`-created_at`) to show recent TODOs at the top
   - Can be overridden in queries if needed

## Next Steps

1. Create views to display and manage TODOs
2. Configure URLs for TODO operations (CRUD)
3. Create templates for the frontend
4. Add form handling for creating/editing TODOs
5. Implement user authentication (optional)
6. Add REST API endpoints (optional)

## Common Operations

### Create a TODO
```python
Todo.objects.create(description="Buy groceries")
```

### Mark as complete
```python
todo = Todo.objects.get(id=1)
todo.is_done = True
todo.completed_date = date.today()
todo.save()
```

### Get all pending TODOs
```python
pending = Todo.objects.filter(is_done=False)
```

### Get all completed TODOs
```python
completed = Todo.objects.filter(is_done=True)
```

### Delete a TODO
```python
todo = Todo.objects.get(id=1)
todo.delete()
```

### Update description
```python
todo = Todo.objects.get(id=1)
todo.description = "Updated description"
todo.save()
```

## Troubleshooting

### Migration Issues

If migrations fail:
```bash
# Check migration status
python manage.py showmigrations

# Create migrations again
python manage.py makemigrations todos

# Apply specific migration
python manage.py migrate todos 0001
```

### Database Issues

If you need to reset the database:
```bash
# Delete database file
rm db.sqlite3

# Delete migrations (except __init__.py)
rm todos/migrations/0001_initial.py

# Recreate migrations and database
python manage.py makemigrations
python manage.py migrate
```

## References

- [Django Models Documentation](https://docs.djangoproject.com/en/5.2/topics/db/models/)
- [Django Admin Documentation](https://docs.djangoproject.com/en/5.2/ref/contrib/admin/)
- [Django Migrations Documentation](https://docs.djangoproject.com/en/5.2/topics/migrations/)

