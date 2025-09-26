from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.core.paginator import Paginator
from django.db.models import Q
from django.utils import timezone
from django.views.decorators.http import require_http_methods
import json
from datetime import datetime, timedelta

from .models import Event, News, AcademicYear, Semester, EventCategory
from .forms import EventForm, NewsForm


def calendar_view(request):
    """Display the main calendar view"""
    events = Event.objects.filter(
        is_published=True,
        start_date__gte=timezone.now() - timedelta(days=30)
    ).select_related('category', 'organizer')
    
    # Get current academic year and semester
    current_academic_year = AcademicYear.objects.filter(is_active=True).first()
    current_semester = Semester.objects.filter(is_active=True).first()
    
    context = {
        'events': events,
        'current_academic_year': current_academic_year,
        'current_semester': current_semester,
        'categories': EventCategory.objects.filter(is_active=True),
    }
    return render(request, 'events/calendar.html', context)


def calendar_events_api(request):
    """API endpoint for calendar events (for FullCalendar.js)"""
    start = request.GET.get('start')
    end = request.GET.get('end')
    
    if start and end:
        start_date = datetime.fromisoformat(start.replace('Z', '+00:00'))
        end_date = datetime.fromisoformat(end.replace('Z', '+00:00'))
        
        events = Event.objects.filter(
            is_published=True,
            start_date__lte=end_date,
            end_date__gte=start_date
        ).select_related('category')
    else:
        events = Event.objects.filter(is_published=True)
    
    event_list = []
    for event in events:
        event_data = {
            'id': event.id,
            'title': event.title,
            'start': event.start_date.isoformat(),
            'end': event.end_date.isoformat(),
            'allDay': event.all_day,
            'backgroundColor': event.category.color if event.category else '#007bff',
            'borderColor': event.category.color if event.category else '#007bff',
            'textColor': '#ffffff',
            'description': event.description,
            'location': event.location,
            'url': f'/events/events/{event.id}/',
        }
        event_list.append(event_data)
    
    return JsonResponse(event_list, safe=False)


def event_list(request):
    """List all published events"""
    events_list = Event.objects.filter(is_published=True).select_related(
        'category', 'organizer'
    ).prefetch_related('departments')
    
    # Filter by search query
    search_query = request.GET.get('search', '')
    if search_query:
        events_list = events_list.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(location__icontains=search_query)
        )
    
    # Filter by event type
    event_type = request.GET.get('type', '')
    if event_type:
        events_list = events_list.filter(event_type=event_type)
    
    # Filter by category
    category_id = request.GET.get('category', '')
    if category_id:
        events_list = events_list.filter(category_id=category_id)
    
    # Pagination
    paginator = Paginator(events_list, 12)
    page_number = request.GET.get('page')
    events = paginator.get_page(page_number)
    
    context = {
        'events': events,
        'search_query': search_query,
        'event_types': Event.EVENT_TYPES,
        'categories': EventCategory.objects.filter(is_active=True),
        'selected_type': event_type,
        'selected_category': category_id,
    }
    return render(request, 'events/event_list.html', context)


def event_detail(request, pk):
    """Display event details"""
    event = get_object_or_404(
        Event.objects.select_related('category', 'organizer').prefetch_related('departments'),
        pk=pk,
        is_published=True
    )
    
    # Get related events
    related_events = Event.objects.filter(
        category=event.category,
        is_published=True
    ).exclude(pk=event.pk)[:3]
    
    context = {
        'event': event,
        'related_events': related_events,
    }
    return render(request, 'events/event_detail.html', context)


@login_required
def event_create(request):
    """Create a new event"""
    if not request.user.is_staff:
        messages.error(request, "You don't have permission to create events.")
        return redirect('events:event_list')
    
    if request.method == 'POST':
        form = EventForm(request.POST)
        if form.is_valid():
            event = form.save(commit=False)
            event.created_by = request.user
            event.organizer = request.user
            event.save()
            form.save_m2m()
            messages.success(request, 'Event created successfully!')
            return redirect('events:event_detail', pk=event.pk)
    else:
        form = EventForm()
    
    return render(request, 'events/event_form.html', {'form': form, 'title': 'Create Event'})


@login_required
def event_edit(request, pk):
    """Edit an existing event"""
    event = get_object_or_404(Event, pk=pk)
    
    # Check permissions
    if not (request.user.is_superuser or event.created_by == request.user or event.organizer == request.user):
        messages.error(request, "You don't have permission to edit this event.")
        return redirect('events:event_detail', pk=event.pk)
    
    if request.method == 'POST':
        form = EventForm(request.POST, instance=event)
        if form.is_valid():
            form.save()
            messages.success(request, 'Event updated successfully!')
            return redirect('events:event_detail', pk=event.pk)
    else:
        form = EventForm(instance=event)
    
    return render(request, 'events/event_form.html', {'form': form, 'title': 'Edit Event', 'event': event})


@login_required
@require_http_methods(["POST"])
def event_delete(request, pk):
    """Delete an event"""
    event = get_object_or_404(Event, pk=pk)
    
    # Check permissions
    if not (request.user.is_superuser or event.created_by == request.user):
        messages.error(request, "You don't have permission to delete this event.")
        return redirect('events:event_detail', pk=event.pk)
    
    event.delete()
    messages.success(request, 'Event deleted successfully!')
    return redirect('events:event_list')


def news_list(request):
    """List all published news"""
    news_list = News.objects.filter(
        is_published=True,
        publish_date__lte=timezone.now()
    ).select_related('created_by').prefetch_related('departments')
    
    # Filter by search query
    search_query = request.GET.get('search', '')
    if search_query:
        news_list = news_list.filter(
            Q(title__icontains=search_query) |
            Q(content__icontains=search_query) |
            Q(excerpt__icontains=search_query)
        )
    
    # Pagination
    paginator = Paginator(news_list, 10)
    page_number = request.GET.get('page')
    news = paginator.get_page(page_number)
    
    # Get featured news
    featured_news = News.objects.filter(
        is_published=True,
        is_featured=True,
        publish_date__lte=timezone.now()
    )[:3]
    
    context = {
        'news': news,
        'featured_news': featured_news,
        'search_query': search_query,
    }
    return render(request, 'events/news_list.html', context)


def news_detail(request, slug):
    """Display news details"""
    news = get_object_or_404(
        News.objects.select_related('created_by').prefetch_related('departments', 'related_events'),
        slug=slug,
        is_published=True,
        publish_date__lte=timezone.now()
    )
    
    # Increment view count
    news.views += 1
    news.save(update_fields=['views'])
    
    # Get related news
    related_news = News.objects.filter(
        is_published=True,
        publish_date__lte=timezone.now()
    ).exclude(pk=news.pk)[:3]
    
    context = {
        'news': news,
        'related_news': related_news,
    }
    return render(request, 'events/news_detail.html', context)


@login_required
def news_create(request):
    """Create a new news article"""
    if not request.user.is_staff:
        messages.error(request, "You don't have permission to create news.")
        return redirect('events:news_list')
    
    if request.method == 'POST':
        form = NewsForm(request.POST, request.FILES)
        if form.is_valid():
            news = form.save(commit=False)
            news.created_by = request.user
            news.save()
            form.save_m2m()
            messages.success(request, 'News article created successfully!')
            return redirect('events:news_detail', slug=news.slug)
    else:
        form = NewsForm()
    
    return render(request, 'events/news_form.html', {'form': form, 'title': 'Create News Article'})


@login_required
def news_edit(request, slug):
    """Edit an existing news article"""
    news = get_object_or_404(News, slug=slug)
    
    # Check permissions
    if not (request.user.is_superuser or news.created_by == request.user):
        messages.error(request, "You don't have permission to edit this news article.")
        return redirect('events:news_detail', slug=news.slug)
    
    if request.method == 'POST':
        form = NewsForm(request.POST, request.FILES, instance=news)
        if form.is_valid():
            form.save()
            messages.success(request, 'News article updated successfully!')
            return redirect('events:news_detail', slug=news.slug)
    else:
        form = NewsForm(instance=news)
    
    return render(request, 'events/news_form.html', {'form': form, 'title': 'Edit News Article', 'news': news})


@login_required
@require_http_methods(["POST"])
def news_delete(request, slug):
    """Delete a news article"""
    news = get_object_or_404(News, slug=slug)
    
    # Check permissions
    if not (request.user.is_superuser or news.created_by == request.user):
        messages.error(request, "You don't have permission to delete this news article.")
        return redirect('events:news_detail', slug=news.slug)
    
    news.delete()
    messages.success(request, 'News article deleted successfully!')
    return redirect('events:news_list')


def upcoming_events_api(request):
    """API endpoint for upcoming events (for homepage)"""
    limit = int(request.GET.get('limit', 5))
    
    events = Event.objects.filter(
        is_published=True,
        show_on_homepage=True,
        start_date__gte=timezone.now()
    ).select_related('category')[:limit]
    
    event_list = []
    for event in events:
        event_data = {
            'id': event.id,
            'title': event.title,
            'start_date': event.start_date.strftime('%Y-%m-%d %H:%M'),
            'location': event.location,
            'event_type': event.get_event_type_display(),
            'priority': event.get_priority_display(),
            'url': f'/events/events/{event.id}/',
        }
        event_list.append(event_data)
    
    return JsonResponse({'events': event_list})


def featured_news_api(request):
    """API endpoint for featured news (for homepage)"""
    limit = int(request.GET.get('limit', 3))
    
    news = News.objects.filter(
        is_published=True,
        is_featured=True,
        publish_date__lte=timezone.now()
    ).select_related('created_by')[:limit]
    
    news_list = []
    for article in news:
        news_data = {
            'id': article.id,
            'title': article.title,
            'excerpt': article.excerpt,
            'publish_date': article.publish_date.strftime('%Y-%m-%d'),
            'author': article.created_by.get_full_name() or article.created_by.username,
            'views': article.views,
            'url': f'/events/news/{article.slug}/',
            'featured_image': article.featured_image.url if article.featured_image else None,
        }
        news_list.append(news_data)
    
    return JsonResponse({'news': news_list})
