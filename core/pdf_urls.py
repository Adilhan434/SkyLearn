"""
URL patterns for PDF reports
"""

from django.urls import path
from .pdf_views import (
    generate_academic_report,
    generate_student_analytics,
    generate_course_report,
    generate_custom_report,
    render_enhanced_lecturer_pdf_list,
    render_enhanced_student_pdf_list,
)

app_name = 'pdf_reports'

urlpatterns = [
    # Comprehensive reports
    path('academic-report/', generate_academic_report, name='academic_report'),
    path('student-analytics/', generate_student_analytics, name='student_analytics'),
    path('course-report/', generate_course_report, name='course_report'),
    path('custom-report/', generate_custom_report, name='custom_report'),
    
    # Enhanced existing reports
    path('lecturers-enhanced/', render_enhanced_lecturer_pdf_list, name='lecturers_enhanced'),
    path('students-enhanced/', render_enhanced_student_pdf_list, name='students_enhanced'),
]
