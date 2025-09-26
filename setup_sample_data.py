#!/usr/bin/env python3

import os
import sys
import django

# Setup Django environment
sys.path.append('/Users/adminbaike/su-system/SU system')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from events.models import AcademicYear, Semester, EventCategory, Event, News
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta

User = get_user_model()

def create_sample_data():
    print("Creating sample data...")
    
    # Create academic year
    academic_year, created = AcademicYear.objects.get_or_create(
        name='2024-2025',
        defaults={
            'start_date': timezone.now().date(),
            'end_date': timezone.now().date() + timedelta(days=365),
            'is_active': True
        }
    )
    print(f"Academic year {'created' if created else 'already exists'}: {academic_year}")
    
    # Create semester  
    semester, created = Semester.objects.get_or_create(
        academic_year=academic_year,
        name='FALL',
        defaults={
            'start_date': timezone.now().date(),
            'end_date': timezone.now().date() + timedelta(days=120),
            'add_drop_start': timezone.now().date(),
            'add_drop_end': timezone.now().date() + timedelta(days=14),
            'is_active': True
        }
    )
    print(f"Semester {'created' if created else 'already exists'}: {semester}")
    
    # Create event categories
    categories_data = [
        {'name': 'Academic', 'color': '#007bff'},
        {'name': 'Administrative', 'color': '#28a745'},
        {'name': 'Social', 'color': '#ffc107'},
        {'name': 'Sports', 'color': '#dc3545'},
    ]
    
    for cat_data in categories_data:
        category, created = EventCategory.objects.get_or_create(
            name=cat_data['name'],
            defaults={'color': cat_data['color']}
        )
        print(f"Category {'created' if created else 'already exists'}: {category}")
    
    # Get or create admin user
    admin_user = User.objects.filter(is_superuser=True).first()
    if not admin_user:
        admin_user = User.objects.create_superuser(
            username='admin',
            email='admin@SU system.com',
            password='admin123'
        )
        print(f"Admin user created: {admin_user}")
    else:
        print(f"Using existing admin user: {admin_user}")
    
    # Create sample events
    academic_category = EventCategory.objects.get(name='Academic')
    social_category = EventCategory.objects.get(name='Social')
    
    events_data = [
        {
            'title': 'Fall Semester Orientation',
            'description': 'Welcome orientation for new students. Learn about campus facilities, academic programs, and meet your fellow students.',
            'event_type': 'ORIENTATION',
            'category': academic_category,
            'priority': 'HIGH',
            'start_date': timezone.now() + timedelta(days=3),
            'end_date': timezone.now() + timedelta(days=3, hours=4),
            'location': 'Main Auditorium',
            'show_on_homepage': True,
        },
        {
            'title': 'Course Registration Deadline',
            'description': 'Last day to register for fall semester courses. Late registration fees apply after this date.',
            'event_type': 'REGISTRATION',
            'category': academic_category,
            'priority': 'URGENT',
            'start_date': timezone.now() + timedelta(days=7),
            'end_date': timezone.now() + timedelta(days=7, hours=1),
            'location': 'Registrar Office',
            'show_on_homepage': True,
        },
        {
            'title': 'Welcome Back Social Event',
            'description': 'Join us for a fun welcome back event with food, music, and games. Great opportunity to meet new friends!',
            'event_type': 'SOCIAL',
            'category': social_category,
            'priority': 'MEDIUM',
            'start_date': timezone.now() + timedelta(days=10),
            'end_date': timezone.now() + timedelta(days=10, hours=6),
            'location': 'Student Center',
            'show_on_homepage': True,
        }
    ]
    
    for event_data in events_data:
        event, created = Event.objects.get_or_create(
            title=event_data['title'],
            defaults={
                **event_data,
                'organizer': admin_user,
                'created_by': admin_user,
            }
        )
        print(f"Event {'created' if created else 'already exists'}: {event}")
    
    # Create sample news
    news_data = [
        {
            'title': 'New Academic Year Begins',
            'content': 'We are excited to welcome all students to the new academic year! This year brings many exciting opportunities and new programs.',
            'excerpt': 'Welcome to the new academic year with exciting opportunities and new programs.',
            'is_featured': True,
        },
        {
            'title': 'Library Hours Extended',
            'content': 'Due to popular demand, the library will now be open 24/7 during exam periods to support student learning.',
            'excerpt': 'Library extends hours to 24/7 during exam periods.',
            'is_featured': True,
        },
        {
            'title': 'New Scholarship Program Announced',
            'content': 'We are pleased to announce a new merit-based scholarship program for outstanding students.',
            'excerpt': 'New merit-based scholarship program now available.',
            'is_featured': True,
        }
    ]
    
    for news_item in news_data:
        news, created = News.objects.get_or_create(
            title=news_item['title'],
            defaults={
                **news_item,
                'created_by': admin_user,
            }
        )
        print(f"News {'created' if created else 'already exists'}: {news}")
    
    print("\nSample data creation completed successfully!")
    print(f"Academic Year: {AcademicYear.objects.count()}")
    print(f"Semesters: {Semester.objects.count()}")
    print(f"Event Categories: {EventCategory.objects.count()}")
    print(f"Events: {Event.objects.count()}")
    print(f"News Articles: {News.objects.count()}")

if __name__ == '__main__':
    create_sample_data()
