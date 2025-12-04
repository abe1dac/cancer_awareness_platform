from django.db import models
from django.contrib.auth import get_user_model
from cancer_info.models import CancerType

User = get_user_model()


class Reaction(models.Model):
    REACTION_CHOICES = [
        ('helpful', 'Helpful'),
        ('informative', 'Informative'),
        ('thankful', 'Thankful'),
        ('inspiring', 'Inspiring'),
        ('sad', 'Sad'),
        ('worried', 'Worried'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reactions')
    cancer_type = models.ForeignKey(CancerType, on_delete=models.CASCADE, related_name='reactions')
    reaction_type = models.CharField(max_length=20, choices=REACTION_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['user', 'cancer_type']
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.reaction_type} on {self.cancer_type.name}"


class Comment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comments')
    cancer_type = models.ForeignKey(CancerType, on_delete=models.CASCADE, related_name='comments')
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='replies')
    content = models.TextField()

    # Doctor Verification
    is_verified = models.BooleanField(default=False)
    verified_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='verified_comments'
    )
    verified_at = models.DateTimeField(null=True, blank=True)

    # Moderation
    is_approved = models.BooleanField(default=True)
    reported_count = models.PositiveIntegerField(default=0)
    is_edited = models.BooleanField(default=False)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['cancer_type', 'created_at']),
            models.Index(fields=['user', 'created_at']),
        ]

    def __str__(self):
        return f"Comment by {self.user.username} on {self.cancer_type.name}"

    def get_reply_count(self):
        return self.replies.count()

    @property
    def is_reply(self):
        return self.parent is not None


class SavedArticle(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='saved_articles')
    cancer_type = models.ForeignKey(CancerType, on_delete=models.CASCADE, related_name='saved_by')
    collection = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['user', 'cancer_type']
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} saved {self.cancer_type.name}"


class CommentReport(models.Model):
    REPORT_REASONS = [
        ('spam', 'Spam'),
        ('inappropriate', 'Inappropriate Content'),
        ('harassment', 'Harassment'),
        ('misinformation', 'Medical Misinformation'),
        ('other', 'Other'),
    ]

    comment = models.ForeignKey(Comment, on_delete=models.CASCADE, related_name='reports')
    reporter = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reported_comments')
    reason = models.CharField(max_length=20, choices=REPORT_REASONS)
    description = models.TextField(blank=True)
    is_resolved = models.BooleanField(default=False)
    resolved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='resolved_reports'
    )
    resolved_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['comment', 'reporter']

    def __str__(self):
        return f"Report on comment {self.comment.id} by {self.reporter.username}"


class Notification(models.Model):
    NOTIFICATION_TYPES = [
        ('new_comment', 'New Comment'),
        ('comment_reply', 'Comment Reply'),
        ('comment_verified', 'Comment Verified'),
        ('new_cancer_info', 'New Cancer Information'),
        ('reaction', 'Reaction Received'),
        ('system', 'System Notification'),
        ('follow_up', 'Follow-up Reminder'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)
    title = models.CharField(max_length=200)
    message = models.TextField()

    # Related objects
    cancer_type = models.ForeignKey(
        CancerType,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='notifications'
    )
    comment = models.ForeignKey(
        Comment,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='notifications'
    )
    actor = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='actor_notifications'
    )

    # Status
    is_read = models.BooleanField(default=False)
    email_sent = models.BooleanField(default=False)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'is_read', 'created_at']),
        ]

    def __str__(self):
        return f"Notification for {self.user.username}: {self.title}"

    def mark_as_read(self):
        if not self.is_read:
            self.is_read = True
            from django.utils import timezone
            self.read_at = timezone.now()
            self.save()


class UserPreference(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='preferences')

    # Notification preferences
    email_notifications = models.BooleanField(default=True)
    push_notifications = models.BooleanField(default=True)

    # Content preferences
    preferred_categories = models.ManyToManyField('cancer_info.Category', blank=True)
    show_graphic_content = models.BooleanField(default=False)
    language = models.CharField(max_length=10, default='en')

    # Privacy settings
    show_reactions = models.BooleanField(default=True)
    show_comments = models.BooleanField(default=True)
    profile_public = models.BooleanField(default=True)

    # Accessibility
    high_contrast = models.BooleanField(default=False)
    font_size = models.CharField(max_length=20, default='medium')
    text_to_speech = models.BooleanField(default=False)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Preferences for {self.user.username}"