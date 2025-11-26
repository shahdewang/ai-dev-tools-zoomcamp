from django.db import models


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
