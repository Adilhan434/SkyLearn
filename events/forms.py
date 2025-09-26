from django import forms
from django.utils import timezone
from .models import Event, News, EventCategory, AcademicYear, Semester
from course.models import Program


class EventForm(forms.ModelForm):
    """Form for creating and editing events"""
    
    class Meta:
        model = Event
        fields = [
            'title', 'description', 'event_type', 'category', 'priority',
            'start_date', 'end_date', 'all_day', 'location',
            'for_students', 'for_lecturers', 'for_staff', 'departments',
            'is_published', 'show_on_homepage'
        ]
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter event title'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Enter event description'
            }),
            'event_type': forms.Select(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'priority': forms.Select(attrs={'class': 'form-control'}),
            'start_date': forms.DateTimeInput(attrs={
                'class': 'form-control',
                'type': 'datetime-local'
            }),
            'end_date': forms.DateTimeInput(attrs={
                'class': 'form-control',
                'type': 'datetime-local'
            }),
            'location': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter event location'
            }),
            'departments': forms.CheckboxSelectMultiple(attrs={
                'class': 'form-check-input'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Set default organizer to current user if available
        if 'organizer' in self.fields:
            self.fields['organizer'].widget = forms.HiddenInput()
        
        # Filter active categories
        self.fields['category'].queryset = EventCategory.objects.filter(is_active=True)
        
        # Add CSS classes to checkboxes
        self.fields['all_day'].widget.attrs.update({'class': 'form-check-input'})
        self.fields['for_students'].widget.attrs.update({'class': 'form-check-input'})
        self.fields['for_lecturers'].widget.attrs.update({'class': 'form-check-input'})
        self.fields['for_staff'].widget.attrs.update({'class': 'form-check-input'})
        self.fields['is_published'].widget.attrs.update({'class': 'form-check-input'})
        self.fields['show_on_homepage'].widget.attrs.update({'class': 'form-check-input'})

    def clean(self):
        cleaned_data = super().clean()
        start_date = cleaned_data.get('start_date')
        end_date = cleaned_data.get('end_date')

        if start_date and end_date:
            if end_date <= start_date:
                raise forms.ValidationError("End date must be after start date.")
            
            # Check if start date is not in the past (for new events)
            if not self.instance.pk and start_date < timezone.now():
                raise forms.ValidationError("Start date cannot be in the past.")

        return cleaned_data


class NewsForm(forms.ModelForm):
    """Form for creating and editing news"""
    
    class Meta:
        model = News
        fields = [
            'title', 'content', 'excerpt', 'featured_image',
            'is_published', 'is_featured', 'publish_date',
            'departments', 'related_events'
        ]
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter news title'
            }),
            'content': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 10,
                'placeholder': 'Enter news content'
            }),
            'excerpt': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Enter a short excerpt (optional)'
            }),
            'featured_image': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*'
            }),
            'publish_date': forms.DateTimeInput(attrs={
                'class': 'form-control',
                'type': 'datetime-local'
            }),
            'departments': forms.CheckboxSelectMultiple(attrs={
                'class': 'form-check-input'
            }),
            'related_events': forms.CheckboxSelectMultiple(attrs={
                'class': 'form-check-input'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Set default publish date to now
        if not self.instance.pk:
            self.fields['publish_date'].initial = timezone.now()
        
        # Add CSS classes to checkboxes
        self.fields['is_published'].widget.attrs.update({'class': 'form-check-input'})
        self.fields['is_featured'].widget.attrs.update({'class': 'form-check-input'})
        
        # Filter related events to only show published ones
        self.fields['related_events'].queryset = Event.objects.filter(is_published=True)

    def clean_publish_date(self):
        publish_date = self.cleaned_data.get('publish_date')
        
        # Allow past dates for editing existing news
        if self.instance.pk:
            return publish_date
            
        # For new news, warn if publish date is far in the future
        if publish_date and publish_date > timezone.now() + timezone.timedelta(days=30):
            raise forms.ValidationError("Publish date seems too far in the future.")
        
        return publish_date


class EventFilterForm(forms.Form):
    """Form for filtering events"""
    search = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Search events...'
        })
    )
    
    event_type = forms.ChoiceField(
        required=False,
        choices=[('', 'All Types')] + Event.EVENT_TYPES,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    category = forms.ModelChoiceField(
        required=False,
        queryset=EventCategory.objects.filter(is_active=True),
        empty_label="All Categories",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    priority = forms.ChoiceField(
        required=False,
        choices=[('', 'All Priorities')] + Event.PRIORITY_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    date_from = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    
    date_to = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )


class NewsFilterForm(forms.Form):
    """Form for filtering news"""
    search = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Search news...'
        })
    )
    
    featured_only = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    
    date_from = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    
    date_to = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
