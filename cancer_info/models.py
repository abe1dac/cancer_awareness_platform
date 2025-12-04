from django.db import models
from django.utils.text import slugify
from django.urls import reverse
from ckeditor.fields import RichTextField
from django.contrib.auth import get_user_model

User = get_user_model()


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, blank=True)
    color = models.CharField(max_length=20, default='#007bff')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['name']

    def __str__(self):
        return self.name


class Symptom(models.Model):
    name = models.CharField(max_length=200, unique=True)
    description = models.TextField(blank=True)
    severity_level = models.CharField(
        max_length=20,
        choices=[
            ('mild', 'Mild'),
            ('moderate', 'Moderate'),
            ('severe', 'Severe'),
            ('emergency', 'Emergency')
        ],
        default='moderate'
    )
    body_system = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class RiskFactor(models.Model):
    name = models.CharField(max_length=200, unique=True)
    description = models.TextField(blank=True)
    risk_level = models.CharField(
        max_length=20,
        choices=[
            ('low', 'Low Risk'),
            ('moderate', 'Moderate Risk'),
            ('high', 'High Risk'),
            ('very_high', 'Very High Risk')
        ],
        default='moderate'
    )
    is_modifiable = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Treatment(models.Model):
    TREATMENT_TYPE_CHOICES = [
        ('surgery', 'Surgery'),
        ('radiation', 'Radiation Therapy'),
        ('chemotherapy', 'Chemotherapy'),
        ('immunotherapy', 'Immunotherapy'),
        ('targeted', 'Targeted Therapy'),
        ('hormone', 'Hormone Therapy'),
        ('stem_cell', 'Stem Cell Transplant'),
        ('precision', 'Precision Medicine'),
        ('palliative', 'Palliative Care'),
        ('alternative', 'Alternative Medicine'),
        ('clinical_trial', 'Clinical Trial'),
    ]

    name = models.CharField(max_length=200)
    treatment_type = models.CharField(max_length=50, choices=TREATMENT_TYPE_CHOICES)
    description = models.TextField()
    success_rate = models.FloatField(null=True, blank=True)
    side_effects = models.TextField(blank=True)
    cost_range = models.CharField(max_length=100, blank=True)
    duration = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['name', 'treatment_type']

    def __str__(self):
        return f"{self.name} ({self.get_treatment_type_display()})"


class PreventionMethod(models.Model):
    name = models.CharField(max_length=200, unique=True)
    description = models.TextField()
    effectiveness = models.CharField(
        max_length=20,
        choices=[
            ('low', 'Low'),
            ('moderate', 'Moderate'),
            ('high', 'High'),
            ('very_high', 'Very High')
        ],
        default='moderate'
    )
    difficulty = models.CharField(
        max_length=20,
        choices=[
            ('easy', 'Easy'),
            ('moderate', 'Moderate'),
            ('difficult', 'Difficult')
        ],
        default='moderate'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class CancerType(models.Model):
    SEVERITY_LEVELS = [
        ('stage_i', 'Stage I'),
        ('stage_ii', 'Stage II'),
        ('stage_iii', 'Stage III'),
        ('stage_iv', 'Stage IV'),
    ]

    GENDER_CHOICES = [
        ('both', 'Both'),
        ('male', 'Male'),
        ('female', 'Female'),
    ]

    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('archived', 'Archived'),
    ]

    # Basic Information
    name = models.CharField(max_length=200, unique=True)
    slug = models.SlugField(max_length=250, unique=True, blank=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True)
    icd_code = models.CharField(max_length=20, blank=True)

    # Detailed Information
    overview = RichTextField()
    detailed_description = RichTextField()

    # Medical Information
    symptoms = models.ManyToManyField(Symptom, related_name='cancer_types', blank=True)
    risk_factors = models.ManyToManyField(RiskFactor, related_name='cancer_types', blank=True)
    treatments = models.ManyToManyField(Treatment, related_name='cancer_types', blank=True)
    prevention_methods = models.ManyToManyField(PreventionMethod, related_name='cancer_types', blank=True)

    # Statistics
    incidence_rate = models.FloatField(help_text="Cases per 100,000 people", null=True, blank=True)
    survival_rate_1_year = models.FloatField(null=True, blank=True)
    survival_rate_5_year = models.FloatField(null=True, blank=True)
    survival_rate_10_year = models.FloatField(null=True, blank=True)
    mortality_rate = models.FloatField(null=True, blank=True)

    # Demographics
    age_groups_affected = models.CharField(max_length=500, blank=True)
    gender_affected = models.CharField(max_length=10, choices=GENDER_CHOICES, default='both')
    most_common_age = models.CharField(max_length=100, blank=True)

    # Media
    featured_image = models.ImageField(upload_to='cancer_images/', blank=True)
    infographic = models.ImageField(upload_to='infographics/', blank=True)

    # Metadata
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='cancer_types')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    is_featured = models.BooleanField(default=False)
    views = models.PositiveIntegerField(default=0)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(null=True, blank=True)

    # Related Resources
    research_articles = models.TextField(blank=True, help_text="Links to research articles")
    external_links = models.TextField(blank=True, help_text="Links to external resources")

    class Meta:
        ordering = ['name']
        indexes = [
            models.Index(fields=['status', 'published_at']),
            models.Index(fields=['category']),
            models.Index(fields=['author']),
        ]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        if self.status == 'published' and not self.published_at:
            from django.utils import timezone
            self.published_at = timezone.now()
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('cancer_detail', kwargs={'slug': self.slug})

    def get_related_cancers(self):
        """Get related cancers from same category"""
        return CancerType.objects.filter(
            category=self.category,
            status='published'
        ).exclude(id=self.id)[:5]

    @property
    def is_published(self):
        return self.status == 'published'

    @property
    def total_reactions(self):
        return self.reactions.count()

    @property
    def total_comments(self):
        return self.comments.filter(parent__isnull=True).count()


class CancerStatistics(models.Model):
    cancer_type = models.OneToOneField(CancerType, on_delete=models.CASCADE, related_name='stats')
    year = models.IntegerField()

    # Global Statistics
    global_new_cases = models.PositiveIntegerField(null=True, blank=True)
    global_deaths = models.PositiveIntegerField(null=True, blank=True)

    # Regional Statistics (if available)
    region_stats = models.JSONField(default=dict, blank=True)

    # Age Distribution
    age_distribution = models.JSONField(default=dict, blank=True)

    # Trends
    trend_data = models.JSONField(default=dict, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = 'Cancer Statistics'
        unique_together = ['cancer_type', 'year']

    def __str__(self):
        return f"{self.cancer_type.name} Stats - {self.year}"