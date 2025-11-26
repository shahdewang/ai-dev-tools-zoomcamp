from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from datetime import date
from .models import Todo
from .forms import TodoForm


def todo_list(request):
    """Display list of all TODOs."""
    todos = Todo.objects.all()
    
    # Separate todos into categories
    pending_todos = todos.filter(is_done=False)
    completed_todos = todos.filter(is_done=True)
    
    # Get overdue todos
    overdue_todos = pending_todos.filter(due_date__lt=date.today())
    
    context = {
        'todos': todos,
        'pending_todos': pending_todos,
        'completed_todos': completed_todos,
        'overdue_todos': overdue_todos,
        'today': date.today(),
    }
    return render(request, 'todos/todo_list.html', context)


def todo_create(request):
    """Create a new TODO item."""
    if request.method == 'POST':
        form = TodoForm(request.POST)
        if form.is_valid():
            todo = form.save()
            messages.success(request, f'TODO "{todo.description[:50]}" created successfully!')
            return redirect('todo_list')
    else:
        form = TodoForm()
    
    context = {
        'form': form,
        'title': 'Create TODO',
        'button_text': 'Create',
    }
    return render(request, 'todos/todo_form.html', context)


def todo_edit(request, pk):
    """Edit an existing TODO item."""
    todo = get_object_or_404(Todo, pk=pk)
    
    if request.method == 'POST':
        form = TodoForm(request.POST, instance=todo)
        if form.is_valid():
            todo = form.save()
            messages.success(request, f'TODO "{todo.description[:50]}" updated successfully!')
            return redirect('todo_list')
    else:
        form = TodoForm(instance=todo)
    
    context = {
        'form': form,
        'todo': todo,
        'title': 'Edit TODO',
        'button_text': 'Update',
    }
    return render(request, 'todos/todo_form.html', context)


def todo_delete(request, pk):
    """Delete a TODO item."""
    todo = get_object_or_404(Todo, pk=pk)
    
    if request.method == 'POST':
        description = todo.description[:50]
        todo.delete()
        messages.success(request, f'TODO "{description}" deleted successfully!')
        return redirect('todo_list')
    
    context = {
        'todo': todo,
    }
    return render(request, 'todos/todo_delete.html', context)


def todo_toggle_done(request, pk):
    """Toggle the done status of a TODO item."""
    todo = get_object_or_404(Todo, pk=pk)
    
    if request.method == 'POST':
        todo.is_done = not todo.is_done
        
        # Set completed_date when marking as done
        if todo.is_done:
            todo.completed_date = date.today()
            messages.success(request, f'TODO "{todo.description[:50]}" marked as completed!')
        else:
            todo.completed_date = None
            messages.info(request, f'TODO "{todo.description[:50]}" marked as pending!')
        
        todo.save()
    
    return redirect('todo_list')


def todo_detail(request, pk):
    """Display detailed view of a TODO item."""
    todo = get_object_or_404(Todo, pk=pk)
    
    # Calculate if overdue
    is_overdue = False
    if todo.due_date and not todo.is_done:
        is_overdue = todo.due_date < date.today()
    
    context = {
        'todo': todo,
        'is_overdue': is_overdue,
        'today': date.today(),
    }
    return render(request, 'todos/todo_detail.html', context)
