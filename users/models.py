from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _


class User(AbstractUser):
    USER_TYPE_CHOICES = (
        ('doctor', 'Doctor/Medical Professional'),
        ('regular', 'Regular User'),
        ('admin', 'Administrator'),
    )

    user_type = models.CharField(
        max_length=20,
        choices=USER_TYPE_CHOICES,
        default='regular'
    )
    email = models.EmailField(_('email address'), unique=True)
    profile_picture = models.ImageField(
        upload_to='profile_pics/',
        default='profile_pics/default.png'
    )
    bio = models.TextField(blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    location = models.CharField(max_length=255, blank=True)
    phone_number = models.CharField(max_length=20, blank=True)

    # Social fields
    twitter_handle = models.CharField(max_length=50, blank=True)
    linkedin_profile = models.URLField(blank=True)

    # Settings
    email_notifications = models.BooleanField(default=True)
    email_updates = models.BooleanField(default=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date_joined']

    def __str__(self):
        return f"{self.username} ({self.get_user_type_display()})"

    @property
    def is_doctor(self):
        return self.user_type == 'doctor'

    @property
    def is_regular_user(self):
        return self.user_type == 'regular'

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()


class DoctorProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='doctor_profile')

    # Medical credentials
    medical_license_number = models.CharField(max_length=100, unique=True)
    specialization = models.CharField(max_length=200)
    hospital_affiliation = models.CharField(max_length=255, blank=True)
    years_of_experience = models.PositiveIntegerField(default=0)

    # Education
    medical_school = models.CharField(max_length=255, blank=True)
    graduation_year = models.IntegerField(null=True, blank=True)

    # Certifications
    board_certified = models.BooleanField(default=False)
    certifications = models.TextField(blank=True)

    # Areas of expertise (for filtering/searching)
    areas_of_expertise = models.TextField(blank=True)

    # Verification
    is_verified = models.BooleanField(default=False)
    verified_at = models.DateTimeField(null=True, blank=True)
    verified_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='verified_doctors'
    )

    # Statistics
    total_posts = models.PositiveIntegerField(default=0)
    total_reactions = models.PositiveIntegerField(default=0)
    total_comments = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"Dr. {self.user.full_name} - {self.specialization}"


class UserActivity(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='activities')
    activity_type = models.CharField(max_length=50)
    description = models.TextField()
    cancer_type = models.ForeignKey(
        'cancer_info.CancerType',
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'User activities'

    def __str__(self):
        return f"{self.user.username} - {self.activity_type}"