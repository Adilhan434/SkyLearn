from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils import timezone
from django.db import models
from .models import AcademicYear, Semester, EventCategory, Event, News


@admin.register(AcademicYear)
class AcademicYearAdmin(admin.ModelAdmin):
    list_display = ['name', 'start_date', 'end_date', 'is_active', 'created_at']
    list_filter = ['is_active', 'start_date']
    search_fields = ['name']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'start_date', 'end_date', 'is_active')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def save_model(self, request, obj, form, change):
        # Ensure only one academic year is active
        if obj.is_active:
            AcademicYear.objects.filter(is_active=True).update(is_active=False)
        super().save_model(request, obj, form, change)


@admin.register(Semester)
class SemesterAdmin(admin.ModelAdmin):
    list_display = ['__str__', 'start_date', 'end_date', 'is_active', 'add_drop_period_status']
    list_filter = ['is_active', 'name', 'academic_year', 'start_date']
    search_fields = ['academic_year__name']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('academic_year', 'name', 'start_date', 'end_date', 'is_active')
        }),
        ('Add/Drop Period', {
            'fields': ('add_drop_start', 'add_drop_end'),
            'description': 'Define the period when students can add or drop courses.'
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def add_drop_period_status(self, obj):
        if obj.is_add_drop_period():
            return format_html('<span style="color: green;">Active</span>')
        return format_html('<span style="color: red;">Inactive</span>')
    add_drop_period_status.short_description = 'Add/Drop Status'


@admin.register(EventCategory)
class EventCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'color_display', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name']
    readonly_fields = ['created_at']

    def color_display(self, obj):
        return format_html(
            '<div style="width: 30px; height: 20px; background-color: {}; border: 1px solid #ddd;"></div>',
            obj.color
        )
    color_display.short_description = 'Color'


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ['title', 'event_type', 'start_date', 'end_date', 'priority', 'is_published', 'show_on_homepage']
    list_filter = [
        'event_type', 'priority', 'is_published', 'show_on_homepage', 
        'for_students', 'for_lecturers', 'for_staff', 'start_date', 'category'
    ]
    search_fields = ['title', 'description', 'location']
    readonly_fields = ['created_at', 'updated_at']
    filter_horizontal = ['departments']
    date_hierarchy = 'start_date'
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'description', 'event_type', 'category', 'priority')
        }),
        ('Date & Time', {
            'fields': ('start_date', 'end_date', 'all_day', 'location')
        }),
        ('Audience & Publishing', {
            'fields': (
                'for_students', 'for_lecturers', 'for_staff', 
                'departments', 'is_published', 'show_on_homepage'
            )
        }),
        ('Organization', {
            'fields': ('organizer', 'created_by')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def save_model(self, request, obj, form, change):
        if not change:  # If creating a new event
            obj.created_by = request.user
            if not obj.organizer:
                obj.organizer = request.user
        super().save_model(request, obj, form, change)

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        # Non-superusers can only see events they created or organize
        return qs.filter(models.Q(created_by=request.user) | models.Q(organizer=request.user))


@admin.register(News)
class NewsAdmin(admin.ModelAdmin):
    list_display = ['title', 'is_published', 'is_featured', 'publish_date', 'views', 'created_by']
    list_filter = ['is_published', 'is_featured', 'publish_date', 'created_by']
    search_fields = ['title', 'content', 'excerpt']
    readonly_fields = ['slug', 'views', 'created_at', 'updated_at']
    filter_horizontal = ['departments', 'related_events']
    date_hierarchy = 'publish_date'
    prepopulated_fields = {'slug': ('title',)}
    
    fieldsets = (
        ('Content', {
            'fields': ('title', 'slug', 'excerpt', 'content', 'featured_image')
        }),
        ('Publishing', {
            'fields': ('is_published', 'is_featured', 'publish_date')
        }),
        ('Targeting & Relations', {
            'fields': ('departments', 'related_events'),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('created_by', 'views', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def save_model(self, request, obj, form, change):
        if not change:  # If creating a new news article
            obj.created_by = request.user
        super().save_model(request, obj, form, change)

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        # Non-superusers can only see news they created
        return qs.filter(created_by=request.user)


# Custom admin site configuration
admin.site.site_header = "SU system School Administration"
admin.site.site_title = "SU system Admin"
admin.site.index_title = "Welcome to SU system Administration"
