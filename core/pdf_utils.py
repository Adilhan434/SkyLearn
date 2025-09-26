"""
PDF Report Generation Utilities for SU system Learning Management System
Using xhtml2pdf for template-based PDF generation
"""

import os
from django.conf import settings
from django.http import HttpResponse
from django.template.loader import get_template
from xhtml2pdf import pisa
from django.utils import timezone
from io import BytesIO
import base64


class PDFReportGenerator:
    """
    Enhanced PDF Report Generator using xhtml2pdf
    Provides utilities for generating professional PDF reports
    """
    
    def __init__(self):
        self.default_css_path = os.path.join(settings.STATICFILES_DIRS[0], 'css', 'pdf_reports.css')
    
    def generate_pdf_response(self, template_path, context, filename=None):
        """
        Generate PDF response from template
        
        Args:
            template_path (str): Path to the HTML template
            context (dict): Context data for template rendering
            filename (str): Optional filename for download
            
        Returns:
            HttpResponse: PDF response
        """
        if filename is None:
            filename = f"report_{timezone.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        
        # Add common context variables
        context.update({
            'generated_at': timezone.now(),
            'system_name': 'SU system Learning Management System',
            'logo_url': os.path.join(settings.STATIC_URL, 'img', 'brand.png'),
        })
        
        template = get_template(template_path)
        html = template.render(context)
        
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = f'filename="{filename}"'
        
        # Generate PDF
        pisa_status = pisa.CreatePDF(
            html,
            dest=response,
            encoding='utf-8'
        )
        
        if pisa_status.err:
            return HttpResponse(f'Error generating PDF: <pre>{html}</pre>')
        
        return response
    
    def generate_pdf_file(self, template_path, context, output_path):
        """
        Generate PDF file and save to filesystem
        
        Args:
            template_path (str): Path to the HTML template
            context (dict): Context data for template rendering
            output_path (str): Path to save the PDF file
            
        Returns:
            bool: True if successful, False otherwise
        """
        context.update({
            'generated_at': timezone.now(),
            'system_name': 'SU system Learning Management System',
            'logo_url': os.path.join(settings.STATIC_URL, 'img', 'brand.png'),
        })
        
        template = get_template(template_path)
        html = template.render(context)
        
        with open(output_path, 'wb') as pdf_file:
            pisa_status = pisa.CreatePDF(html, dest=pdf_file, encoding='utf-8')
            return not pisa_status.err
    
    def generate_chart_data_url(self, chart_data, chart_type='bar'):
        """
        Generate Chart.js chart as data URL for PDF embedding
        Note: This would typically require a headless browser or chart generation service
        For now, returns placeholder
        """
        # This is a placeholder - in production, you'd use a service like
        # Puppeteer, Selenium, or a chart generation API
        return "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8/5+hHgAHggJ/PchI7wAAAABJRU5ErkJggg=="
    
    def add_watermark(self, content, watermark_text="CONFIDENTIAL"):
        """
        Add watermark to PDF content
        """
        # This could be enhanced to add actual watermarks
        return content


def create_report_context(title, description, data, extra_context=None):
    """
    Create standardized context for PDF reports
    
    Args:
        title (str): Report title
        description (str): Report description
        data: Main data for the report
        extra_context (dict): Additional context variables
        
    Returns:
        dict: Complete context for template rendering
    """
    context = {
        'report_title': title,
        'report_description': description,
        'report_data': data,
        'generated_at': timezone.now(),
        'generated_by': None,  # This should be set by the view
        'total_records': len(data) if hasattr(data, '__len__') else 0,
    }
    
    if extra_context:
        context.update(extra_context)
    
    return context


def calculate_statistics(queryset, fields=None):
    """
    Calculate basic statistics for a queryset
    
    Args:
        queryset: Django queryset
        fields (list): Fields to calculate statistics for
        
    Returns:
        dict: Statistics dictionary
    """
    stats = {
        'total_count': queryset.count(),
        'field_stats': {}
    }
    
    if fields:
        for field in fields:
            if hasattr(queryset.first(), field):
                # Add field-specific statistics here
                pass
    
    return stats
