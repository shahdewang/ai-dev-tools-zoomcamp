from django import forms
from .models import Todo


class TodoForm(forms.ModelForm):
    """Form for creating and editing TODO items."""
    
    class Meta:
        model = Todo
        fields = ['description', 'due_date', 'is_done']
        widgets = {
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Enter TODO description...'
            }),
            'due_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'is_done': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }
        labels = {
            'description': 'Description',
            'due_date': 'Due Date',
            'is_done': 'Completed',
        }
        help_texts = {
            'description': 'Enter a detailed description of the TODO item',
            'due_date': 'Optional: Set a deadline for this TODO',
            'is_done': 'Check to mark this TODO as completed',
        }

