from django.contrib import admin
from .models import Todo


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
