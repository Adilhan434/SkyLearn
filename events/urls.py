from django.urls import path
from . import views

app_name = 'events'

urlpatterns = [
    # Calendar views
    path('', views.calendar_view, name='calendar'),
    path('calendar/', views.calendar_view, name='calendar_view'),
    path('calendar/api/events/', views.calendar_events_api, name='calendar_events_api'),
    
    # Event views
    path('events/', views.event_list, name='event_list'),
    path('events/<int:pk>/', views.event_detail, name='event_detail'),
    path('events/create/', views.event_create, name='event_create'),
    path('events/<int:pk>/edit/', views.event_edit, name='event_edit'),
    path('events/<int:pk>/delete/', views.event_delete, name='event_delete'),
    
    # News views
    path('news/', views.news_list, name='news_list'),
    path('news/<slug:slug>/', views.news_detail, name='news_detail'),
    path('news/create/', views.news_create, name='news_create'),
    path('news/<slug:slug>/edit/', views.news_edit, name='news_edit'),
    path('news/<slug:slug>/delete/', views.news_delete, name='news_delete'),
    
    # API endpoints
    path('api/upcoming-events/', views.upcoming_events_api, name='upcoming_events_api'),
    path('api/featured-news/', views.featured_news_api, name='featured_news_api'),
]
