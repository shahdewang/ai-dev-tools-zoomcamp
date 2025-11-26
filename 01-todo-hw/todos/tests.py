from django.test import TestCase, Client
from django.urls import reverse, resolve
from datetime import date, timedelta
from .models import Todo
from .forms import TodoForm
from . import views


class TodoModelTest(TestCase):
    """Test cases for the Todo model."""
    
    def test_todo_creation(self):
        """Test creating a TODO with all fields."""
        todo = Todo.objects.create(
            description="Test TODO with all fields",
            due_date=date.today() + timedelta(days=7),
            is_done=True,
            completed_date=date.today()
        )
        self.assertEqual(todo.description, "Test TODO with all fields")
        self.assertEqual(todo.due_date, date.today() + timedelta(days=7))
        self.assertTrue(todo.is_done)
        self.assertEqual(todo.completed_date, date.today())
    
    def test_todo_creation_minimal(self):
        """Test creating a TODO with only required fields."""
        todo = Todo.objects.create(description="Minimal TODO")
        self.assertEqual(todo.description, "Minimal TODO")
        self.assertIsNone(todo.due_date)
        self.assertFalse(todo.is_done)
        self.assertIsNone(todo.completed_date)
    
    def test_todo_string_representation(self):
        """Test the __str__ method returns correct format."""
        # Test pending TODO
        todo_pending = Todo.objects.create(description="Test pending TODO")
        self.assertIn("○", str(todo_pending))
        self.assertIn("Test pending TODO", str(todo_pending))
        
        # Test completed TODO
        todo_done = Todo.objects.create(description="Test completed TODO", is_done=True)
        self.assertIn("✓", str(todo_done))
        self.assertIn("Test completed TODO", str(todo_done))
    
    def test_todo_string_truncation(self):
        """Test __str__ method truncates long descriptions."""
        long_description = "A" * 100
        todo = Todo.objects.create(description=long_description)
        str_repr = str(todo)
        self.assertLess(len(str_repr), len(long_description))
        self.assertIn("...", str_repr)
    
    def test_todo_ordering(self):
        """Test TODOs are ordered by creation date (newest first)."""
        todo1 = Todo.objects.create(description="First TODO")
        todo2 = Todo.objects.create(description="Second TODO")
        todo3 = Todo.objects.create(description="Third TODO")
        
        todos = Todo.objects.all()
        self.assertEqual(todos[0], todo3)
        self.assertEqual(todos[1], todo2)
        self.assertEqual(todos[2], todo1)
    
    def test_default_values(self):
        """Test default values are set correctly."""
        todo = Todo.objects.create(description="Test defaults")
        self.assertFalse(todo.is_done)
        self.assertIsNone(todo.due_date)
        self.assertIsNone(todo.completed_date)
    
    def test_auto_timestamps(self):
        """Test created_at and updated_at are set automatically."""
        todo = Todo.objects.create(description="Test timestamps")
        self.assertIsNotNone(todo.created_at)
        self.assertIsNotNone(todo.updated_at)
        
        # Test updated_at changes on save
        old_updated_at = todo.updated_at
        todo.description = "Updated description"
        todo.save()
        self.assertGreater(todo.updated_at, old_updated_at)
    
    def test_completed_date_optional(self):
        """Test completed_date can be null."""
        todo = Todo.objects.create(description="Test optional completed date")
        self.assertIsNone(todo.completed_date)
    
    def test_due_date_optional(self):
        """Test due_date can be null."""
        todo = Todo.objects.create(description="Test optional due date")
        self.assertIsNone(todo.due_date)


class TodoFormTest(TestCase):
    """Test cases for the TodoForm."""
    
    def test_form_valid_data(self):
        """Test form with valid data should be valid."""
        form_data = {
            'description': 'Test TODO',
            'due_date': date.today() + timedelta(days=7),
            'is_done': False
        }
        form = TodoForm(data=form_data)
        self.assertTrue(form.is_valid())
    
    def test_form_missing_description(self):
        """Test form without description should be invalid."""
        form_data = {
            'due_date': date.today() + timedelta(days=7),
            'is_done': False
        }
        form = TodoForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('description', form.errors)
    
    def test_form_with_due_date(self):
        """Test form with due date should be valid."""
        form_data = {
            'description': 'TODO with due date',
            'due_date': date.today() + timedelta(days=7),
            'is_done': False
        }
        form = TodoForm(data=form_data)
        self.assertTrue(form.is_valid())
    
    def test_form_without_due_date(self):
        """Test form without due date should be valid (optional field)."""
        form_data = {
            'description': 'TODO without due date',
            'is_done': False
        }
        form = TodoForm(data=form_data)
        self.assertTrue(form.is_valid())
    
    def test_form_is_done_default(self):
        """Test is_done checkbox behavior."""
        # Test with is_done True
        form_data = {
            'description': 'Completed TODO',
            'is_done': True
        }
        form = TodoForm(data=form_data)
        self.assertTrue(form.is_valid())
        
        # Test with is_done False
        form_data['is_done'] = False
        form = TodoForm(data=form_data)
        self.assertTrue(form.is_valid())
    
    def test_form_fields_present(self):
        """Test all expected fields are in the form."""
        form = TodoForm()
        self.assertIn('description', form.fields)
        self.assertIn('due_date', form.fields)
        self.assertIn('is_done', form.fields)
    
    def test_form_widgets(self):
        """Test form widgets have correct CSS classes."""
        form = TodoForm()
        self.assertIn('form-control', form.fields['description'].widget.attrs.get('class', ''))
        self.assertIn('form-control', form.fields['due_date'].widget.attrs.get('class', ''))
        self.assertIn('form-check-input', form.fields['is_done'].widget.attrs.get('class', ''))


class TodoListViewTest(TestCase):
    """Test cases for the todo_list view."""
    
    def setUp(self):
        """Set up test data."""
        self.client = Client()
        self.url = reverse('todo_list')
    
    def test_list_view_empty(self):
        """Test list view with no TODOs displays correctly."""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'No TODOs yet')
    
    def test_list_view_with_todos(self):
        """Test TODOs display in list."""
        todo = Todo.objects.create(description="Test TODO in list")
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test TODO in list")
    
    def test_list_view_separates_pending_and_completed(self):
        """Test pending and completed TODOs are shown separately."""
        pending = Todo.objects.create(description="Pending TODO", is_done=False)
        completed = Todo.objects.create(description="Completed TODO", is_done=True)
        
        response = self.client.get(self.url)
        self.assertContains(response, "Pending TODOs")
        self.assertContains(response, "Completed TODOs")
    
    def test_list_view_shows_statistics(self):
        """Test correct counts for total, pending, completed, overdue."""
        Todo.objects.create(description="Pending 1", is_done=False)
        Todo.objects.create(description="Pending 2", is_done=False)
        Todo.objects.create(description="Completed", is_done=True)
        Todo.objects.create(
            description="Overdue",
            is_done=False,
            due_date=date.today() - timedelta(days=1)
        )
        
        response = self.client.get(self.url)
        self.assertEqual(response.context['todos'].count(), 4)
        self.assertEqual(response.context['pending_todos'].count(), 3)
        self.assertEqual(response.context['completed_todos'].count(), 1)
        self.assertEqual(response.context['overdue_todos'].count(), 1)
    
    def test_list_view_identifies_overdue(self):
        """Test overdue TODOs are detected correctly."""
        overdue = Todo.objects.create(
            description="Overdue TODO",
            is_done=False,
            due_date=date.today() - timedelta(days=1)
        )
        
        response = self.client.get(self.url)
        self.assertIn(overdue, response.context['overdue_todos'])
    
    def test_list_view_url(self):
        """Test list view is accessible at root URL."""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
    
    def test_list_view_uses_correct_template(self):
        """Test list view uses the correct template."""
        response = self.client.get(self.url)
        self.assertTemplateUsed(response, 'todos/todo_list.html')


class TodoCreateViewTest(TestCase):
    """Test cases for the todo_create view."""
    
    def setUp(self):
        """Set up test data."""
        self.client = Client()
        self.url = reverse('todo_create')
    
    def test_create_view_get(self):
        """Test GET request shows empty form."""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response.context['form'], TodoForm)
    
    def test_create_view_post_valid(self):
        """Test valid POST creates TODO and redirects."""
        data = {
            'description': 'New TODO from test',
            'due_date': date.today() + timedelta(days=7),
            'is_done': False
        }
        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Todo.objects.filter(description='New TODO from test').exists())
    
    def test_create_view_post_invalid(self):
        """Test invalid POST redisplays form with errors."""
        data = {
            'due_date': date.today() + timedelta(days=7),
            'is_done': False
        }  # Missing required description
        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context['form'].is_valid())
        self.assertIn('description', response.context['form'].errors)
    
    def test_create_view_success_message(self):
        """Test success message is shown after creation."""
        data = {
            'description': 'TODO with success message',
            'is_done': False
        }
        response = self.client.post(self.url, data, follow=True)
        messages = list(response.context['messages'])
        self.assertEqual(len(messages), 1)
        self.assertIn('created successfully', str(messages[0]))
    
    def test_create_view_url(self):
        """Test create view is accessible at /create/."""
        response = self.client.get('/create/')
        self.assertEqual(response.status_code, 200)
    
    def test_create_view_uses_correct_template(self):
        """Test create view uses the correct template."""
        response = self.client.get(self.url)
        self.assertTemplateUsed(response, 'todos/todo_form.html')


class TodoEditViewTest(TestCase):
    """Test cases for the todo_edit view."""
    
    def setUp(self):
        """Set up test data."""
        self.client = Client()
        self.todo = Todo.objects.create(
            description="TODO to edit",
            due_date=date.today() + timedelta(days=7)
        )
        self.url = reverse('todo_edit', args=[self.todo.pk])
    
    def test_edit_view_get(self):
        """Test GET request shows pre-filled form."""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response.context['form'], TodoForm)
        self.assertEqual(response.context['form'].instance, self.todo)
    
    def test_edit_view_post_valid(self):
        """Test valid POST updates TODO and redirects."""
        data = {
            'description': 'Updated TODO description',
            'due_date': date.today() + timedelta(days=14),
            'is_done': True
        }
        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, 302)
        self.todo.refresh_from_db()
        self.assertEqual(self.todo.description, 'Updated TODO description')
        self.assertTrue(self.todo.is_done)
    
    def test_edit_view_post_invalid(self):
        """Test invalid POST redisplays form with errors."""
        data = {
            'description': '',  # Invalid: empty description
            'is_done': False
        }
        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context['form'].is_valid())
        self.assertIn('description', response.context['form'].errors)
    
    def test_edit_view_success_message(self):
        """Test success message is shown after update."""
        data = {
            'description': 'Updated with message',
            'is_done': False
        }
        response = self.client.post(self.url, data, follow=True)
        messages = list(response.context['messages'])
        self.assertEqual(len(messages), 1)
        self.assertIn('updated successfully', str(messages[0]))
    
    def test_edit_view_nonexistent_todo(self):
        """Test returns 404 for invalid TODO ID."""
        url = reverse('todo_edit', args=[99999])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)
    
    def test_edit_view_url(self):
        """Test edit view is accessible at /<pk>/edit/."""
        response = self.client.get(f'/{self.todo.pk}/edit/')
        self.assertEqual(response.status_code, 200)
    
    def test_edit_view_uses_correct_template(self):
        """Test edit view uses the correct template."""
        response = self.client.get(self.url)
        self.assertTemplateUsed(response, 'todos/todo_form.html')


class TodoDeleteViewTest(TestCase):
    """Test cases for the todo_delete view."""
    
    def setUp(self):
        """Set up test data."""
        self.client = Client()
        self.todo = Todo.objects.create(description="TODO to delete")
        self.url = reverse('todo_delete', args=[self.todo.pk])
    
    def test_delete_view_get(self):
        """Test GET request shows confirmation page."""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Are you sure")
        self.assertContains(response, self.todo.description)
    
    def test_delete_view_post(self):
        """Test POST request deletes TODO and redirects."""
        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Todo.objects.filter(pk=self.todo.pk).exists())
    
    def test_delete_view_success_message(self):
        """Test success message is shown after deletion."""
        response = self.client.post(self.url, follow=True)
        messages = list(response.context['messages'])
        self.assertEqual(len(messages), 1)
        self.assertIn('deleted successfully', str(messages[0]))
    
    def test_delete_view_nonexistent_todo(self):
        """Test returns 404 for invalid TODO ID."""
        url = reverse('todo_delete', args=[99999])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)
    
    def test_delete_view_url(self):
        """Test delete view is accessible at /<pk>/delete/."""
        response = self.client.get(f'/{self.todo.pk}/delete/')
        self.assertEqual(response.status_code, 200)
    
    def test_delete_view_uses_correct_template(self):
        """Test delete view uses the correct template."""
        response = self.client.get(self.url)
        self.assertTemplateUsed(response, 'todos/todo_delete.html')
    
    def test_delete_actually_removes_todo(self):
        """Test TODO is actually removed from database."""
        todo_id = self.todo.pk
        self.assertTrue(Todo.objects.filter(pk=todo_id).exists())
        self.client.post(self.url)
        self.assertFalse(Todo.objects.filter(pk=todo_id).exists())


class TodoToggleDoneViewTest(TestCase):
    """Test cases for the todo_toggle_done view."""
    
    def setUp(self):
        """Set up test data."""
        self.client = Client()
        self.todo = Todo.objects.create(
            description="TODO to toggle",
            is_done=False
        )
        self.url = reverse('todo_toggle_done', args=[self.todo.pk])
    
    def test_toggle_pending_to_done(self):
        """Test marking as done sets is_done=True and completed_date."""
        self.assertFalse(self.todo.is_done)
        self.assertIsNone(self.todo.completed_date)
        
        response = self.client.post(self.url)
        self.todo.refresh_from_db()
        
        self.assertTrue(self.todo.is_done)
        self.assertEqual(self.todo.completed_date, date.today())
    
    def test_toggle_done_to_pending(self):
        """Test marking as pending sets is_done=False and clears completed_date."""
        self.todo.is_done = True
        self.todo.completed_date = date.today()
        self.todo.save()
        
        response = self.client.post(self.url)
        self.todo.refresh_from_db()
        
        self.assertFalse(self.todo.is_done)
        self.assertIsNone(self.todo.completed_date)
    
    def test_toggle_success_message(self):
        """Test appropriate message is shown."""
        response = self.client.post(self.url, follow=True)
        messages = list(response.context['messages'])
        self.assertEqual(len(messages), 1)
        self.assertIn('marked as', str(messages[0]))
    
    def test_toggle_redirects_to_list(self):
        """Test redirects to list after toggle."""
        response = self.client.post(self.url)
        self.assertRedirects(response, reverse('todo_list'))
    
    def test_toggle_nonexistent_todo(self):
        """Test returns 404 for invalid TODO ID."""
        url = reverse('todo_toggle_done', args=[99999])
        response = self.client.post(url)
        self.assertEqual(response.status_code, 404)
    
    def test_toggle_post_only(self):
        """Test only POST method is effective."""
        # GET should still return 302 but not toggle
        initial_status = self.todo.is_done
        response = self.client.get(self.url)
        self.todo.refresh_from_db()
        self.assertEqual(self.todo.is_done, initial_status)


class TodoDetailViewTest(TestCase):
    """Test cases for the todo_detail view."""
    
    def setUp(self):
        """Set up test data."""
        self.client = Client()
        self.todo = Todo.objects.create(
            description="Detailed TODO",
            due_date=date.today() + timedelta(days=7),
            is_done=False
        )
        self.url = reverse('todo_detail', args=[self.todo.pk])
    
    def test_detail_view_displays_todo(self):
        """Test detail view shows complete TODO information."""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.todo.description)
        self.assertContains(response, self.todo.due_date.strftime('%Y'))
    
    def test_detail_view_overdue_detection(self):
        """Test correctly identifies overdue TODOs."""
        overdue_todo = Todo.objects.create(
            description="Overdue TODO",
            due_date=date.today() - timedelta(days=1),
            is_done=False
        )
        url = reverse('todo_detail', args=[overdue_todo.pk])
        response = self.client.get(url)
        self.assertTrue(response.context['is_overdue'])
    
    def test_detail_view_not_overdue_when_completed(self):
        """Test completed TODOs are not marked as overdue."""
        completed_todo = Todo.objects.create(
            description="Completed TODO",
            due_date=date.today() - timedelta(days=1),
            is_done=True
        )
        url = reverse('todo_detail', args=[completed_todo.pk])
        response = self.client.get(url)
        self.assertFalse(response.context['is_overdue'])
    
    def test_detail_view_nonexistent_todo(self):
        """Test returns 404 for invalid TODO ID."""
        url = reverse('todo_detail', args=[99999])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)
    
    def test_detail_view_url(self):
        """Test detail view is accessible at /<pk>/."""
        response = self.client.get(f'/{self.todo.pk}/')
        self.assertEqual(response.status_code, 200)
    
    def test_detail_view_uses_correct_template(self):
        """Test detail view uses the correct template."""
        response = self.client.get(self.url)
        self.assertTemplateUsed(response, 'todos/todo_detail.html')
    
    def test_detail_view_context(self):
        """Test context contains expected variables."""
        response = self.client.get(self.url)
        self.assertIn('todo', response.context)
        self.assertIn('is_overdue', response.context)
        self.assertIn('today', response.context)


class TodoURLTest(TestCase):
    """Test cases for URL routing."""
    
    def test_list_url_resolves(self):
        """Test root URL resolves to todo_list view."""
        resolver = resolve('/')
        self.assertEqual(resolver.func, views.todo_list)
    
    def test_create_url_resolves(self):
        """Test /create/ resolves to todo_create view."""
        resolver = resolve('/create/')
        self.assertEqual(resolver.func, views.todo_create)
    
    def test_detail_url_resolves(self):
        """Test /<pk>/ resolves to todo_detail view."""
        resolver = resolve('/1/')
        self.assertEqual(resolver.func, views.todo_detail)
    
    def test_edit_url_resolves(self):
        """Test /<pk>/edit/ resolves to todo_edit view."""
        resolver = resolve('/1/edit/')
        self.assertEqual(resolver.func, views.todo_edit)
    
    def test_delete_url_resolves(self):
        """Test /<pk>/delete/ resolves to todo_delete view."""
        resolver = resolve('/1/delete/')
        self.assertEqual(resolver.func, views.todo_delete)
    
    def test_toggle_url_resolves(self):
        """Test /<pk>/toggle/ resolves to todo_toggle_done view."""
        resolver = resolve('/1/toggle/')
        self.assertEqual(resolver.func, views.todo_toggle_done)
    
    def test_list_url_reverse(self):
        """Test reverse URL lookup works for all named URLs."""
        self.assertEqual(reverse('todo_list'), '/')
        self.assertEqual(reverse('todo_create'), '/create/')
        self.assertEqual(reverse('todo_detail', args=[1]), '/1/')
        self.assertEqual(reverse('todo_edit', args=[1]), '/1/edit/')
        self.assertEqual(reverse('todo_delete', args=[1]), '/1/delete/')
        self.assertEqual(reverse('todo_toggle_done', args=[1]), '/1/toggle/')


class TodoIntegrationTest(TestCase):
    """Integration tests for complete workflows."""
    
    def setUp(self):
        """Set up test data."""
        self.client = Client()
    
    def test_complete_workflow(self):
        """Test Create → View → Edit → Complete → Delete workflow."""
        # Create
        create_data = {
            'description': 'Integration test TODO',
            'due_date': date.today() + timedelta(days=7),
            'is_done': False
        }
        response = self.client.post(reverse('todo_create'), create_data)
        todo = Todo.objects.get(description='Integration test TODO')
        
        # View detail
        response = self.client.get(reverse('todo_detail', args=[todo.pk]))
        self.assertEqual(response.status_code, 200)
        
        # Edit
        edit_data = {
            'description': 'Updated integration TODO',
            'due_date': date.today() + timedelta(days=10),
            'is_done': False
        }
        response = self.client.post(reverse('todo_edit', args=[todo.pk]), edit_data)
        todo.refresh_from_db()
        self.assertEqual(todo.description, 'Updated integration TODO')
        
        # Complete
        response = self.client.post(reverse('todo_toggle_done', args=[todo.pk]))
        todo.refresh_from_db()
        self.assertTrue(todo.is_done)
        
        # Delete
        response = self.client.post(reverse('todo_delete', args=[todo.pk]))
        self.assertFalse(Todo.objects.filter(pk=todo.pk).exists())
    
    def test_overdue_workflow(self):
        """Test creating TODO with past due date and verify overdue detection."""
        # Create TODO with past due date
        todo = Todo.objects.create(
            description="Overdue TODO",
            due_date=date.today() - timedelta(days=5),
            is_done=False
        )
        
        # Check list view identifies it as overdue
        response = self.client.get(reverse('todo_list'))
        self.assertIn(todo, response.context['overdue_todos'])
        
        # Check detail view shows overdue status
        response = self.client.get(reverse('todo_detail', args=[todo.pk]))
        self.assertTrue(response.context['is_overdue'])
        
        # Complete the TODO - should no longer be overdue
        self.client.post(reverse('todo_toggle_done', args=[todo.pk]))
        response = self.client.get(reverse('todo_detail', args=[todo.pk]))
        self.assertFalse(response.context['is_overdue'])
    
    def test_statistics_accuracy(self):
        """Test statistics are accurate with mixed TODOs."""
        # Create various TODOs
        Todo.objects.create(description="Pending 1", is_done=False)
        Todo.objects.create(description="Pending 2", is_done=False)
        Todo.objects.create(description="Completed 1", is_done=True)
        Todo.objects.create(description="Completed 2", is_done=True)
        Todo.objects.create(
            description="Overdue 1",
            is_done=False,
            due_date=date.today() - timedelta(days=1)
        )
        
        response = self.client.get(reverse('todo_list'))
        
        self.assertEqual(response.context['todos'].count(), 5)
        self.assertEqual(response.context['pending_todos'].count(), 3)
        self.assertEqual(response.context['completed_todos'].count(), 2)
        self.assertEqual(response.context['overdue_todos'].count(), 1)
    
    def test_multiple_todos_display(self):
        """Test multiple TODOs display correctly in list."""
        todos = []
        for i in range(10):
            todos.append(Todo.objects.create(
                description=f"TODO {i}",
                is_done=(i % 2 == 0)
            ))
        
        response = self.client.get(reverse('todo_list'))
        
        # All TODOs should be in the response
        for todo in todos:
            self.assertContains(response, f"TODO {todo.pk - 1}")
    
    def test_form_validation_flow(self):
        """Test submitting invalid form, correcting errors, and resubmitting."""
        # Submit invalid form (missing description)
        invalid_data = {
            'due_date': date.today() + timedelta(days=7),
            'is_done': False
        }
        response = self.client.post(reverse('todo_create'), invalid_data)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context['form'].is_valid())
        self.assertIn('description', response.context['form'].errors)
        
        # Submit valid form
        valid_data = {
            'description': 'Valid TODO after correction',
            'due_date': date.today() + timedelta(days=7),
            'is_done': False
        }
        response = self.client.post(reverse('todo_create'), valid_data)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Todo.objects.filter(description='Valid TODO after correction').exists())
    
    def test_toggle_multiple_times(self):
        """Test toggling TODO status multiple times."""
        todo = Todo.objects.create(description="Toggle test", is_done=False)
        
        # Toggle to done
        self.client.post(reverse('todo_toggle_done', args=[todo.pk]))
        todo.refresh_from_db()
        self.assertTrue(todo.is_done)
        self.assertIsNotNone(todo.completed_date)
        
        # Toggle back to pending
        self.client.post(reverse('todo_toggle_done', args=[todo.pk]))
        todo.refresh_from_db()
        self.assertFalse(todo.is_done)
        self.assertIsNone(todo.completed_date)
        
        # Toggle to done again
        self.client.post(reverse('todo_toggle_done', args=[todo.pk]))
        todo.refresh_from_db()
        self.assertTrue(todo.is_done)
        self.assertIsNotNone(todo.completed_date)
