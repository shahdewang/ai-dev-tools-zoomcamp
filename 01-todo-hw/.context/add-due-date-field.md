# Adding Due Date Field to Todo Model

This document outlines the steps taken to add a `due_date` field to the Todo model.

## Overview

Added a new `due_date` field to allow users to assign deadlines to their TODO items. This field is optional and can be used to track when a TODO should be completed.

## Changes Made

### 1. Updated Todo Model

Added `due_date` field to `todos/models.py`:

```python
due_date = models.DateField(
    null=True,
    blank=True,
    help_text="Due date for the TODO item"
)
```

**Field Details:**
- **Type**: DateField
- **Required**: No (null=True, blank=True)
- **Purpose**: Store the deadline/due date for a TODO item
- **Position**: Placed before `completed_date` for logical ordering

### Complete Model Structure

```python
class Todo(models.Model):
    """Model representing a TODO item."""
    
    description = models.TextField(
        help_text="Description of the TODO item"
    )
    due_date = models.DateField(
        null=True,
        blank=True,
        help_text="Due date for the TODO item"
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
```

### 2. Updated Admin Interface

Modified `todos/admin.py` to include the `due_date` field:

**List Display:**
- Added `due_date` to the list of displayed columns
- Order: description_preview, is_done, **due_date**, completed_date, created_at, updated_at

**List Filters:**
- Added `due_date` filter to allow filtering TODOs by due date

**Fieldsets:**
- Added `due_date` to the "Dates" fieldset alongside `completed_date`

```python
@admin.register(Todo)
class TodoAdmin(admin.ModelAdmin):
    """Admin interface for Todo model."""
    
    list_display = ('description_preview', 'is_done', 'due_date', 'completed_date', 'created_at', 'updated_at')
    list_filter = ('is_done', 'due_date', 'completed_date', 'created_at')
    search_fields = ('description',)
    date_hierarchy = 'created_at'
    ordering = ('-created_at',)
    
    fieldsets = (
        ('TODO Information', {
            'fields': ('description', 'is_done')
        }),
        ('Dates', {
            'fields': ('due_date', 'completed_date',)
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

### 3. Database Migration

**Migration File Created:** `todos/migrations/0002_todo_due_date.py`

**Command Used:**
```bash
python manage.py makemigrations
```

**Output:**
```
Migrations for 'todos':
  todos/migrations/0002_todo_due_date.py
    + Add field due_date to todo
```

**Migration Applied:**
```bash
python manage.py migrate
```

**Output:**
```
Operations to perform:
  Apply all migrations: admin, auth, contenttypes, sessions, todos
Running migrations:
  Applying todos.0002_todo_due_date... OK
```

### 4. Verification

**Command:**
```bash
python manage.py check
```

**Result:**
```
System check identified no issues (0 silenced).
```

## Database Schema Update

The `todos_todo` table now includes the new field:

```sql
ALTER TABLE todos_todo ADD COLUMN due_date DATE NULL;
```

**Complete Table Structure:**
```sql
CREATE TABLE todos_todo (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    description TEXT NOT NULL,
    due_date DATE NULL,
    completed_date DATE NULL,
    is_done BOOLEAN NOT NULL DEFAULT 0,
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL
);
```

## Use Cases

### 1. Creating a TODO with Due Date

```python
from todos.models import Todo
from datetime import date, timedelta

# Create TODO with due date
todo = Todo.objects.create(
    description="Submit project report",
    due_date=date.today() + timedelta(days=7)
)
```

### 2. Updating Due Date

```python
todo = Todo.objects.get(id=1)
todo.due_date = date.today() + timedelta(days=3)
todo.save()
```

### 3. Querying TODOs by Due Date

```python
from datetime import date

# Get overdue TODOs
overdue = Todo.objects.filter(
    due_date__lt=date.today(),
    is_done=False
)

# Get TODOs due today
due_today = Todo.objects.filter(due_date=date.today())

# Get TODOs due this week
from datetime import timedelta
end_of_week = date.today() + timedelta(days=7)
due_this_week = Todo.objects.filter(
    due_date__lte=end_of_week,
    due_date__gte=date.today()
)

# Get TODOs without due date
no_due_date = Todo.objects.filter(due_date__isnull=True)
```

### 4. Ordering by Due Date

```python
# Urgent first (earliest due date)
urgent_todos = Todo.objects.filter(is_done=False).order_by('due_date')

# Include TODOs without due date at the end
all_todos = Todo.objects.order_by('due_date', '-created_at')
```

## Field Comparison

| Field | Purpose | Required | Auto-generated |
|-------|---------|----------|----------------|
| `due_date` | When TODO should be completed | No | No |
| `completed_date` | When TODO was actually completed | No | No |
| `created_at` | When TODO was created | Yes | Yes |
| `updated_at` | When TODO was last modified | Yes | Yes |

## Design Decisions

### Why Optional?

The `due_date` field is optional (null=True, blank=True) because:
1. Not all TODOs require a deadline
2. Allows flexibility for different types of tasks
3. Users can add due dates later if needed

### Why DateField Instead of DateTimeField?

- Most TODO deadlines are day-based rather than time-specific
- Simpler for users to input and understand
- Can be extended to DateTimeField later if time precision is needed

### Field Ordering

Placed `due_date` before `completed_date` in the model definition for logical flow:
1. Description (what to do)
2. Due Date (when it should be done)
3. Completed Date (when it was done)
4. Is Done (status)
5. Timestamps (metadata)

## Admin Interface Enhancements

### List View
- Due date is now visible in the TODO list
- Can quickly see which TODOs have deadlines
- Filter by due date to find urgent items

### Edit Form
- Due date field is in the "Dates" section
- Grouped with completed_date for logical organization
- Easy to set/update deadlines when editing TODOs

### Filtering Options
Users can now filter by:
- Completion status (is_done)
- Due date range
- Completion date range
- Creation date range

## Future Enhancements

### Possible Additions:
1. **Due Date Validation**
   - Warn if due date is in the past when creating/editing
   - Validate that completed_date is after due_date

2. **Automatic Status Tracking**
   - Flag overdue TODOs
   - Calculate days until/past due date

3. **Notifications**
   - Email reminders for upcoming due dates
   - Dashboard alerts for overdue items

4. **Priority System**
   - Auto-prioritize based on due date proximity
   - Color-coding for urgency levels

5. **Recurring TODOs**
   - Support for repeating tasks with automatic due date updates

## Migration History

1. `0001_initial.py` - Initial Todo model creation
2. `0002_todo_due_date.py` - Added due_date field ✓ (Current)

## Files Modified

- `todos/models.py` - Added due_date field
- `todos/admin.py` - Updated admin configuration
- `todos/migrations/0002_todo_due_date.py` - Migration file (auto-generated)
- `db.sqlite3` - Database updated with new column

## Testing the Feature

### Via Django Shell

```bash
python manage.py shell
```

```python
from todos.models import Todo
from datetime import date, timedelta

# Create TODO with due date
todo = Todo.objects.create(
    description="Test with due date",
    due_date=date.today() + timedelta(days=5)
)

# Verify
print(f"TODO: {todo.description}")
print(f"Due: {todo.due_date}")
print(f"Days remaining: {(todo.due_date - date.today()).days}")
```

### Via Django Admin

1. Start server: `python manage.py runserver`
2. Navigate to: `http://127.0.0.1:8000/admin/`
3. Go to "TODOs" section
4. Create/edit a TODO
5. Set due date using the date picker
6. Use the due_date filter in the list view

## Rollback Instructions

If you need to rollback this migration:

```bash
# Revert to previous migration
python manage.py migrate todos 0001_initial

# Remove migration file
rm todos/migrations/0002_todo_due_date.py

# Revert code changes in todos/models.py and todos/admin.py
```

## References

- [Django DateField Documentation](https://docs.djangoproject.com/en/5.2/ref/models/fields/#datefield)
- [Django Migrations Documentation](https://docs.djangoproject.com/en/5.2/topics/migrations/)
- [Django Admin List Display](https://docs.djangoproject.com/en/5.2/ref/contrib/admin/#django.contrib.admin.ModelAdmin.list_display)

