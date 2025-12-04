from django.db import models
from django.contrib.auth import get_user_model
from ckeditor.fields import RichTextField
from django.urls import reverse

User = get_user_model()


class ResourceCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Resource Categories'
        ordering = ['name']

    def __str__(self):
        return self.name


class Resource(models.Model):
    RESOURCE_TYPES = [
        ('pdf', 'PDF Document'),
        ('video', 'Video'),
        ('infographic', 'Infographic'),
        ('article', 'Article'),
        ('link', 'External Link'),
        ('tool', 'Interactive Tool'),
    ]

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=250, unique=True, blank=True)
    resource_type = models.CharField(max_length=20, choices=RESOURCE_TYPES)
    category = models.ForeignKey(ResourceCategory, on_delete=models.SET_NULL, null=True)
    cancer_types = models.ManyToManyField('cancer_info.CancerType', blank=True)

    description = RichTextField()
    thumbnail = models.ImageField(upload_to='resource_thumbnails/', blank=True)

    # File/URL based on resource type
    file = models.FileField(upload_to='resources/files/', blank=True)
    url = models.URLField(blank=True)
    embed_code = models.TextField(blank=True, help_text="For embedding videos or interactive content")

    # Metadata
    author = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    organization = models.CharField(max_length=200, blank=True)
    publish_date = models.DateField(null=True, blank=True)

    # Stats
    downloads = models.PositiveIntegerField(default=0)
    views = models.PositiveIntegerField(default=0)

    # Status
    is_featured = models.BooleanField(default=False)
    is_verified = models.BooleanField(default=False)
    requires_login = models.BooleanField(default=False)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['resource_type', 'is_featured']),
            models.Index(fields=['category', 'created_at']),
        ]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        from django.utils.text import slugify
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('resource_detail', kwargs={'slug': self.slug})

    @property
    def is_downloadable(self):
        return self.resource_type in ['pdf', 'tool'] and bool(self.file)


class FAQ(models.Model):
    question = models.CharField(max_length=500)
    answer = RichTextField()
    category = models.ForeignKey(ResourceCategory, on_delete=models.SET_NULL, null=True)
    cancer_types = models.ManyToManyField('cancer_info.CancerType', blank=True)

    # Metadata
    author = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    is_verified = models.BooleanField(default=False)
    verified_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='verified_faqs'
    )
    verified_at = models.DateTimeField(null=True, blank=True)

    # Stats
    helpful_count = models.PositiveIntegerField(default=0)
    not_helpful_count = models.PositiveIntegerField(default=0)
    views = models.PositiveIntegerField(default=0)

    # Status
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-is_featured', 'question']
        verbose_name = 'FAQ'
        verbose_name_plural = 'FAQs'

    def __str__(self):
        return self.question[:100]

    @property
    def total_views(self):
        return self.views

    @property
    def helpful_percentage(self):
        total = self.helpful_count + self.not_helpful_count
        if total > 0:
            return (self.helpful_count / total) * 100
        return 0


class AwarenessArticle(models.Model):
    ARTICLE_CATEGORIES = [
        ('prevention', 'Prevention Tips'),
        ('early_detection', 'Early Detection'),
        ('treatment', 'Treatment Information'),
        ('lifestyle', 'Healthy Lifestyle'),
        ('nutrition', 'Nutrition & Diet'),
        ('exercise', 'Exercise & Fitness'),
        ('mental_health', 'Mental Health'),
        ('patient_stories', 'Patient Stories'),
        ('research', 'Latest Research'),
    ]

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=250, unique=True, blank=True)
    category = models.CharField(max_length=50, choices=ARTICLE_CATEGORIES)
    cancer_types = models.ManyToManyField('cancer_info.CancerType', blank=True)

    content = RichTextField()
    excerpt = models.TextField(max_length=500, blank=True)
    featured_image = models.ImageField(upload_to='article_images/', blank=True)

    # Author information
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='articles')
    author_bio = models.TextField(blank=True)

    # Metadata
    read_time = models.PositiveIntegerField(help_text="Estimated reading time in minutes", default=5)
    tags = models.CharField(max_length=500, blank=True)

    # Stats
    views = models.PositiveIntegerField(default=0)
    shares = models.PositiveIntegerField(default=0)

    # Status
    is_featured = models.BooleanField(default=False)
    is_published = models.BooleanField(default=True)
    allow_comments = models.BooleanField(default=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['category', 'is_featured']),
            models.Index(fields=['author', 'created_at']),
        ]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        from django.utils.text import slugify
        if not self.slug:
            self.slug = slugify(self.title)
        if self.is_published and not self.published_at:
            from django.utils import timezone
            self.published_at = timezone.now()
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('article_detail', kwargs={'slug': self.slug})

    @property
    def total_comments(self):
        return self.article_comments.count()

    def increment_views(self):
        self.views += 1
        self.save(update_fields=['views'])


class ArticleComment(models.Model):
    article = models.ForeignKey(AwarenessArticle, on_delete=models.CASCADE, related_name='article_comments')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='article_comments')
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='replies')
    content = models.TextField()

    # Moderation
    is_approved = models.BooleanField(default=True)
    reported_count = models.PositiveIntegerField(default=0)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Comment on {self.article.title} by {self.user.username}"

    @property
    def is_reply(self):
        return self.parent is not None