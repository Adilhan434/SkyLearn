from django.db import models
from django.conf import settings
from django.urls import reverse
from django.utils import timezone
from course.models import Program


class AcademicYear(models.Model):
    """Model for academic years"""
    name = models.CharField(max_length=20, help_text="e.g., 2024-2025")
    start_date = models.DateField()
    end_date = models.DateField()
    is_active = models.BooleanField(default=False, help_text="Only one academic year can be active at a time")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-start_date']
        verbose_name = "Academic Year"
        verbose_name_plural = "Academic Years"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if self.is_active:
            # Set all other academic years to inactive
            AcademicYear.objects.filter(is_active=True).update(is_active=False)
        super().save(*args, **kwargs)


class Semester(models.Model):
    """Model for semesters within an academic year"""
    SEMESTER_CHOICES = [
        ('FALL', 'Fall'),
        ('SPRING', 'Spring'),
        ('SUMMER', 'Summer'),
    ]
    
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE, related_name='semesters')
    name = models.CharField(max_length=10, choices=SEMESTER_CHOICES)
    start_date = models.DateField()
    end_date = models.DateField()
    is_active = models.BooleanField(default=False)
    add_drop_start = models.DateField(help_text="Start date for add/drop period")
    add_drop_end = models.DateField(help_text="End date for add/drop period")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['start_date']
        unique_together = ['academic_year', 'name']
        verbose_name = "Semester"
        verbose_name_plural = "Semesters"

    def __str__(self):
        return f"{self.academic_year.name} - {self.get_name_display()}"

    def is_add_drop_period(self):
        """Check if current date is within add/drop period"""
        today = timezone.now().date()
        return self.add_drop_start <= today <= self.add_drop_end

    def save(self, *args, **kwargs):
        if self.is_active:
            # Set all other semesters to inactive
            Semester.objects.filter(is_active=True).update(is_active=False)
        super().save(*args, **kwargs)


class EventCategory(models.Model):
    """Categories for events"""
    name = models.CharField(max_length=50, unique=True)
    color = models.CharField(max_length=7, default="#007bff", help_text="Hex color code for calendar display")
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Event Category"
        verbose_name_plural = "Event Categories"
        ordering = ['name']

    def __str__(self):
        return self.name


class Event(models.Model):
    """Model for school events and calendar entries"""
    EVENT_TYPES = [
        ('ACADEMIC', 'Academic'),
        ('ADMINISTRATIVE', 'Administrative'),
        ('SOCIAL', 'Social'),
        ('SPORTS', 'Sports'),
        ('CULTURAL', 'Cultural'),
        ('HOLIDAY', 'Holiday'),
        ('EXAM', 'Examination'),
        ('REGISTRATION', 'Registration'),
        ('ORIENTATION', 'Orientation'),
        ('GRADUATION', 'Graduation'),
    ]

    PRIORITY_CHOICES = [
        ('LOW', 'Low'),
        ('MEDIUM', 'Medium'),
        ('HIGH', 'High'),
        ('URGENT', 'Urgent'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    event_type = models.CharField(max_length=20, choices=EVENT_TYPES, default='ACADEMIC')
    category = models.ForeignKey(EventCategory, on_delete=models.SET_NULL, null=True, blank=True)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='MEDIUM')
    
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    all_day = models.BooleanField(default=False)
    
    location = models.CharField(max_length=200, blank=True)
    organizer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='organized_events')
    
    # Audience targeting
    for_students = models.BooleanField(default=True)
    for_lecturers = models.BooleanField(default=True)
    for_staff = models.BooleanField(default=True)
    departments = models.ManyToManyField(Program, blank=True, help_text="Leave empty for all departments")
    
    # Display settings
    is_published = models.BooleanField(default=True)
    show_on_homepage = models.BooleanField(default=False, help_text="Show this event on the homepage")
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='created_events')

    class Meta:
        ordering = ['start_date']
        verbose_name = "Event"
        verbose_name_plural = "Events"

    def __str__(self):
        return f"{self.title} - {self.start_date.strftime('%Y-%m-%d')}"

    def get_absolute_url(self):
        return reverse('events:event_detail', kwargs={'pk': self.pk})

    def is_upcoming(self):
        """Check if event is upcoming"""
        return self.start_date > timezone.now()

    def is_ongoing(self):
        """Check if event is currently ongoing"""
        now = timezone.now()
        return self.start_date <= now <= self.end_date

    def duration(self):
        """Get event duration in hours"""
        delta = self.end_date - self.start_date
        return delta.total_seconds() / 3600


class News(models.Model):
    """Model for school news"""
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    content = models.TextField()
    excerpt = models.TextField(max_length=300, blank=True, help_text="Short description for previews")
    
    # Featured image
    featured_image = models.ImageField(upload_to='news/images/', blank=True, null=True)
    
    # Publishing
    is_published = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False, help_text="Show on homepage")
    publish_date = models.DateTimeField(default=timezone.now)
    
    # Targeting
    departments = models.ManyToManyField(Program, blank=True, help_text="Leave empty for all departments")
    
    # Related events
    related_events = models.ManyToManyField(Event, blank=True, help_text="Events related to this news")
    
    # Metadata
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    views = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['-publish_date']
        verbose_name = "News Article"
        verbose_name_plural = "News Articles"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('events:news_detail', kwargs={'slug': self.slug})

    def save(self, *args, **kwargs):
        if not self.slug:
            from django.utils.text import slugify
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)
