from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from .models import Notification, UserPreference
from cancer_info.models import CancerType


def send_notification_email(notification):
    """Send email notification to user"""
    if not notification.user.email or not notification.user.email_notifications:
        return

    subject = f"Cancer Awareness Platform: {notification.title}"
    html_message = render_to_string('emails/notification.html', {
        'notification': notification,
        'user': notification.user
    })
    text_message = render_to_string('emails/notification.txt', {
        'notification': notification,
        'user': notification.user
    })

    try:
        send_mail(
            subject=subject,
            message=text_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[notification.user.email],
            html_message=html_message,
            fail_silently=True
        )
        notification.email_sent = True
        notification.save(update_fields=['email_sent'])
    except Exception as e:
        print(f"Failed to send email notification: {e}")


def send_new_cancer_notification(cancer_type):
    """Send notifications to users interested in this cancer category"""
    users_to_notify = []

    # Get users who have preferences for this category
    preferences = UserPreference.objects.filter(
        preferred_categories=cancer_type.category,
        email_notifications=True
    ).select_related('user')

    for preference in preferences:
        # Create in-app notification
        notification = Notification.objects.create(
            user=preference.user,
            notification_type='new_cancer_info',
            title=f'New Cancer Information: {cancer_type.name}',
            message=f'New information about {cancer_type.name} has been added to the platform.',
            cancer_type=cancer_type
        )

        # Send email if enabled
        if preference.user.email_notifications:
            send_notification_email(notification)


def create_activity_log(user, activity_type, description, cancer_type=None, request=None):
    """Create user activity log entry"""
    from users.models import UserActivity

    activity = UserActivity.objects.create(
        user=user,
        activity_type=activity_type,
        description=description,
        cancer_type=cancer_type
    )

    if request:
        activity.ip_address = request.META.get('REMOTE_ADDR')
        activity.user_agent = request.META.get('HTTP_USER_AGENT', '')
        activity.save()

    return activity


def calculate_engagement_score(user):
    """Calculate user engagement score"""
    from interactions.models import Reaction, Comment
    from cancer_info.models import CancerType

    if user.is_doctor:
        # For doctors: based on posts, reactions, comments
        posts_count = CancerType.objects.filter(author=user, status='published').count()
        reactions_count = Reaction.objects.filter(cancer_type__author=user).count()
        comments_count = Comment.objects.filter(cancer_type__author=user).count()

        score = (posts_count * 10) + (reactions_count * 2) + (comments_count * 5)
    else:
        # For regular users: based on reactions, comments, saved articles
        reactions_count = Reaction.objects.filter(user=user).count()
        comments_count = Comment.objects.filter(user=user).count()
        saved_count = user.saved_articles.count()

        score = (reactions_count * 2) + (comments_count * 5) + (saved_count * 3)

    return min(score, 100)  # Cap at 100