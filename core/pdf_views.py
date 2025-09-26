"""
Enhanced PDF Report Views for SU system LMS
Comprehensive reporting system using xhtml2pdf
"""

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.db.models import Count, Avg, Q
from django.utils import timezone
from datetime import datetime, timedelta

from accounts.decorators import admin_required
from accounts.models import Student, User
from course.models import Course, Program, Upload, UploadVideo, CourseAllocation
from core.models import Session, Semester, ActivityLog, NewsAndEvents
from result.models import TakenCourse, Result
from quiz.models import Quiz, Sitting
from core.pdf_utils import PDFReportGenerator, create_report_context


@login_required
@admin_required
def generate_academic_report(request):
    """Generate comprehensive academic overview report"""
    
    pdf_generator = PDFReportGenerator()
    
    # Gather data
    programs = Program.objects.annotate(
        courses_count=Count('course'),
        students_count=Count('course__takencourse__student', distinct=True)
    )
    
    courses = Course.objects.select_related('program').annotate(
        enrolled_count=Count('takencourse', distinct=True)
    )
    
    sessions = Session.objects.all()
    
    # Recent activities (last 30 days)
    thirty_days_ago = timezone.now() - timedelta(days=30)
    activities = ActivityLog.objects.filter(
        created_at__gte=thirty_days_ago
    ).order_by('-created_at')[:50]
    
    # Statistics
    total_programs = programs.count()
    total_courses = courses.count()
    total_students = Student.objects.count()
    total_lecturers = User.objects.filter(is_lecturer=True).count()
    
    context = create_report_context(
        title="Academic Overview Report",
        description=f"Comprehensive academic report generated on {timezone.now().strftime('%B %d, %Y')}",
        data={
            'programs': programs,
            'courses': courses,
            'sessions': sessions,
            'activities': activities,
        },
        extra_context={
            'total_programs': total_programs,
            'total_courses': total_courses,
            'total_students': total_students,
            'total_lecturers': total_lecturers,
            'generated_by': request.user,
        }
    )
    
    filename = f"academic_report_{timezone.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    return pdf_generator.generate_pdf_response(
        'pdf/academic_report.html',
        context,
        filename
    )


@login_required
@admin_required
def generate_student_analytics(request):
    """Generate student analytics and performance report"""
    
    pdf_generator = PDFReportGenerator()
    
    # Student statistics
    total_students = Student.objects.count()
    active_students = Student.objects.filter(
        student__last_login__gte=timezone.now() - timedelta(days=30)
    ).count()
    
    # Program distribution
    program_distribution = Program.objects.annotate(
        student_count=Count('student', distinct=True)
    ).values(
        'title', 'student_count'
    )
    
    # Calculate percentages
    for program in program_distribution:
        program['program_title'] = program['title']
        program['percentage'] = (program['student_count'] / total_students * 100) if total_students > 0 else 0
    
    # Performance data (mock data - you'll need to implement based on your grading system)
    performance_data = [
        {'grade_range': 'A (90-100)', 'count': 45, 'percentage': 15.0},
        {'grade_range': 'B (80-89)', 'count': 120, 'percentage': 40.0},
        {'grade_range': 'C (70-79)', 'count': 90, 'percentage': 30.0},
        {'grade_range': 'D (60-69)', 'count': 30, 'percentage': 10.0},
        {'grade_range': 'F (0-59)', 'count': 15, 'percentage': 5.0},
    ]
    
    # Top performing students (mock implementation)
    top_students = Student.objects.select_related('student', 'program')[:10]
    for student in top_students:
        student.gpa = 3.8  # Mock GPA - implement based on your system
        student.completed_courses = 12  # Mock - implement based on your system
    
    # Enrollment trends
    enrollment_trends = Course.objects.annotate(
        enrolled_count=Count('takencourse', distinct=True)
    ).select_related('program').values(
        'title', 'program__title', 'enrolled_count'
    )
    
    for course in enrollment_trends:
        course['course_title'] = course['title']
        course['program_title'] = course['program__title']
        course['capacity'] = 50  # Mock capacity
        course['fill_rate'] = (course['enrolled_count'] / 50 * 100) if course['enrolled_count'] else 0
    
    context = create_report_context(
        title="Student Analytics Report",
        description="Comprehensive analysis of student performance and demographics",
        data={},
        extra_context={
            'total_students': total_students,
            'active_students': active_students,
            'average_gpa': 3.2,  # Mock - implement based on your system
            'total_enrollments': TakenCourse.objects.count(),
            'program_distribution': program_distribution,
            'performance_data': performance_data,
            'top_students': top_students,
            'enrollment_trends': enrollment_trends,
            'demographics': [  # Mock demographics
                {'category': 'First Year', 'count': 150},
                {'category': 'Second Year', 'count': 120},
                {'category': 'Third Year', 'count': 90},
                {'category': 'Fourth Year', 'count': 60},
            ],
            'generated_by': request.user,
        }
    )
    
    filename = f"student_analytics_{timezone.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    return pdf_generator.generate_pdf_response(
        'pdf/student_analytics.html',
        context,
        filename
    )


@login_required
@admin_required
def generate_course_report(request):
    """Generate course performance and resource utilization report"""
    
    pdf_generator = PDFReportGenerator()
    
    # Course statistics
    courses = Course.objects.select_related('program').annotate(
        enrolled_count=Count('takencourse', distinct=True)
    )
    
    # Add mock performance data
    for course in courses:
        course.lecturer = None  # You'll need to implement lecturer assignment
        course.pass_rate = 75.5  # Mock - implement based on actual results
        course.average_grade = 82.3  # Mock - implement based on actual grades
    
    # Resource utilization
    resources = []
    for course in courses:
        documents_count = Upload.objects.filter(course=course).count()
        videos_count = UploadVideo.objects.filter(course=course).count()
        quizzes_count = Quiz.objects.filter(course=course).count()
        
        resources.append({
            'course_title': course.title,
            'documents_count': documents_count,
            'videos_count': videos_count,
            'quizzes_count': quizzes_count,
            'total_resources': documents_count + videos_count + quizzes_count,
        })
    
    # Lecturer performance
    lecturers = User.objects.filter(is_lecturer=True)
    lecturer_performance = []
    
    for lecturer in lecturers:
        # Get courses allocated to lecturer
        allocated_courses = CourseAllocation.objects.filter(lecturer=lecturer).first()
        courses_count = allocated_courses.courses.count() if allocated_courses else 0
        
        lecturer_performance.append({
            'name': lecturer.get_full_name,
            'courses_count': courses_count,
            'total_students': 45,  # Mock - implement based on actual data
            'avg_pass_rate': 78.5,  # Mock - implement based on actual results
        })
    
    # Difficulty analysis (mock data)
    difficulty_analysis = {
        'easy_courses': 15,
        'easy_pass_rate': 92.3,
        'moderate_courses': 25,
        'moderate_pass_rate': 78.1,
        'challenging_courses': 18,
        'challenging_pass_rate': 65.4,
        'difficult_courses': 8,
        'difficult_pass_rate': 45.2,
    }
    
    context = create_report_context(
        title="Course Performance Report",
        description="Analysis of course performance, resources, and lecturer effectiveness",
        data={},
        extra_context={
            'total_courses': courses.count(),
            'active_courses': courses.filter(is_current_semester=True).count(),
            'average_enrollment': courses.aggregate(Avg('enrolled_count'))['enrolled_count__avg'] or 0,
            'completion_rate': 76.8,  # Mock - implement based on actual data
            'courses': courses,
            'resources': resources,
            'lecturer_performance': lecturer_performance,
            'difficulty_analysis': difficulty_analysis,
            'generated_by': request.user,
        }
    )
    
    filename = f"course_report_{timezone.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    return pdf_generator.generate_pdf_response(
        'pdf/course_report.html',
        context,
        filename
    )


@login_required
@admin_required
def generate_custom_report(request):
    """Generate custom report based on request parameters"""
    
    report_type = request.GET.get('type', 'academic')
    
    if report_type == 'student':
        return generate_student_analytics(request)
    elif report_type == 'course':
        return generate_course_report(request)
    else:
        return generate_academic_report(request)


# Enhanced versions of existing PDF functions
@login_required
@admin_required
def render_enhanced_lecturer_pdf_list(request):
    """Enhanced lecturer list with additional statistics"""
    
    pdf_generator = PDFReportGenerator()
    
    lecturers = User.objects.filter(is_lecturer=True).select_related()
    
    # Add statistics for each lecturer
    for lecturer in lecturers:
        allocated = CourseAllocation.objects.filter(lecturer=lecturer).first()
        lecturer.courses_assigned = allocated.courses.count() if allocated else 0
        lecturer.total_students = 0  # Calculate based on course enrollments
    
    context = create_report_context(
        title="Lecturers Directory",
        description="Complete list of all lecturers with their assignments",
        data=lecturers,
        extra_context={
            'total_lecturers': lecturers.count(),
            'active_lecturers': lecturers.filter(is_active=True).count(),
            'generated_by': request.user,
        }
    )
    
    filename = f"lecturers_directory_{timezone.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    return pdf_generator.generate_pdf_response(
        'pdf/lecturer_list.html',
        context,
        filename
    )


@login_required
@admin_required
def render_enhanced_student_pdf_list(request):
    """Enhanced student list with additional analytics"""
    
    pdf_generator = PDFReportGenerator()
    
    students = Student.objects.select_related('student', 'program').all()
    
    context = create_report_context(
        title="Students Directory",
        description="Complete list of all registered students",
        data=students,
        extra_context={
            'total_students': students.count(),
            'programs_count': students.values('program').distinct().count(),
            'generated_by': request.user,
        }
    )
    
    filename = f"students_directory_{timezone.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    return pdf_generator.generate_pdf_response(
        'pdf/student_list.html',
        context,
        filename
    )
