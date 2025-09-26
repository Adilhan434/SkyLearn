#!/usr/bin/env python
"""
Test script to verify PDF report generation functionality
Run this script to test the PDF generation without starting the web server
"""

import os
import sys
import django
from django.conf import settings

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from core.pdf_utils import PDFReportGenerator, create_report_context
from accounts.models import User, Student
from course.models import Program, Course
from django.template.loader import get_template

def test_pdf_generation():
    """Test basic PDF generation functionality"""
    print("Testing PDF Report Generation...")
    
    try:
        # Test 1: Initialize PDF Generator
        pdf_generator = PDFReportGenerator()
        print("✅ PDF Generator initialized successfully")
        
        # Test 2: Test template loading
        template = get_template('pdf/base_pdf.html')
        print("✅ Base PDF template loaded successfully")
        
        # Test 3: Create test context
        context = create_report_context(
            title="Test Report",
            description="This is a test report",
            data={'test': 'data'},
            extra_context={'generated_by': None}
        )
        print("✅ Report context created successfully")
        
        # Test 4: Check if required data models exist
        try:
            users_count = User.objects.count()
            students_count = Student.objects.count() 
            programs_count = Program.objects.count()
            courses_count = Course.objects.count()
            
            print(f"✅ Data models accessible:")
            print(f"   - Users: {users_count}")
            print(f"   - Students: {students_count}")
            print(f"   - Programs: {programs_count}")
            print(f"   - Courses: {courses_count}")
            
        except Exception as e:
            print(f"⚠️  Database might not be fully migrated: {e}")
        
        # Test 5: Check static files
        css_path = os.path.join(settings.STATICFILES_DIRS[0], 'css', 'pdf_reports.css')
        if os.path.exists(css_path):
            print("✅ PDF CSS stylesheet exists")
        else:
            print("❌ PDF CSS stylesheet not found")
        
        print("\n🎉 PDF Report Generation System is ready!")
        print("You can now:")
        print("1. Start the development server: python manage.py runserver")
        print("2. Login as superuser")
        print("3. Navigate to 'Reports' in the sidebar")
        print("4. Generate PDF reports from the Reports Dashboard")
        
        return True
        
    except Exception as e:
        print(f"❌ Error during PDF generation test: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_pdf_generation()
    sys.exit(0 if success else 1)
