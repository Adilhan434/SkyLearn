from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.utils.text import slugify
from .models import News, Event


@receiver(pre_save, sender=News)
def generate_news_slug(sender, instance, **kwargs):
    """Generate unique slug for news articles"""
    if not instance.slug:
        instance.slug = slugify(instance.title)
        
        # Ensure slug is unique
        counter = 1
        original_slug = instance.slug
        while News.objects.filter(slug=instance.slug).exclude(pk=instance.pk).exists():
            instance.slug = f"{original_slug}-{counter}"
            counter += 1


@receiver(post_save, sender=Event)
def event_notification(sender, instance, created, **kwargs):
    """Send notifications when important events are created or updated"""
    if created and instance.priority in ['HIGH', 'URGENT']:
        # Here you could add email notifications, push notifications, etc.
        # For now, we'll just pass
        pass
