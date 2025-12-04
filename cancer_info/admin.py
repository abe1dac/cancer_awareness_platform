from django.contrib import admin
from .models import (
    Category, Symptom, RiskFactor, Treatment, PreventionMethod,
    CancerType, CancerStatistics
)
from interactions.models import Comment, Reaction, SavedArticle, CommentReport, Notification
from resources.models import Resource, FAQ, AwarenessArticle, ArticleComment


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_active', 'created_at']
    list_filter = ['is_active']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ['name']}


@admin.register(CancerType)
class CancerTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'author', 'status', 'views', 'created_at']
    list_filter = ['status', 'category', 'gender_affected', 'is_featured']
    search_fields = ['name', 'overview', 'detailed_description']
    readonly_fields = ['views', 'created_at', 'updated_at']
    filter_horizontal = ['symptoms', 'risk_factors', 'treatments', 'prevention_methods']
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'slug', 'category', 'overview', 'detailed_description')
        }),
        ('Medical Information', {
            'fields': ('symptoms', 'risk_factors', 'treatments', 'prevention_methods')
        }),
        ('Statistics', {
            'fields': ('incidence_rate', 'survival_rate_1_year', 'survival_rate_5_year',
                       'survival_rate_10_year', 'mortality_rate')
        }),
        ('Demographics', {
            'fields': ('age_groups_affected', 'gender_affected', 'most_common_age')
        }),
        ('Media', {
            'fields': ('featured_image', 'infographic')
        }),
        ('Metadata', {
            'fields': ('author', 'status', 'is_featured', 'views',
                       'research_articles', 'external_links')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'published_at'),
            'classes': ('collapse',)
        }),
    )

    def save_model(self, request, obj, form, change):
        if not obj.author_id:
            obj.author = request.user
        super().save_model(request, obj, form, change)


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['user', 'cancer_type', 'is_verified', 'is_approved', 'created_at']
    list_filter = ['is_verified', 'is_approved', 'cancer_type']
    search_fields = ['content', 'user__username', 'cancer_type__name']
    readonly_fields = ['created_at', 'updated_at']
    actions = ['approve_comments', 'verify_comments', 'delete_reported_comments']

    def approve_comments(self, request, queryset):
        queryset.update(is_approved=True)
        self.message_user(request, f'{queryset.count()} comments approved.')

    approve_comments.short_description = "Approve selected comments"

    def verify_comments(self, request, queryset):
        queryset.update(is_verified=True, verified_by=request.user)
        self.message_user(request, f'{queryset.count()} comments verified.')

    verify_comments.short_description = "Verify selected comments"

    def delete_reported_comments(self, request, queryset):
        count = queryset.count()
        queryset.delete()
        self.message_user(request, f'{count} reported comments deleted.')

    delete_reported_comments.short_description = "Delete reported comments"


@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    list_display = ['title', 'resource_type', 'category', 'is_verified', 'is_featured', 'downloads']
    list_filter = ['resource_type', 'category', 'is_verified', 'is_featured']
    search_fields = ['title', 'description']
    filter_horizontal = ['cancer_types']
    readonly_fields = ['downloads', 'views', 'created_at', 'updated_at']


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ['question', 'category', 'is_verified', 'is_featured', 'helpful_count', 'views']
    list_filter = ['category', 'is_verified', 'is_featured', 'is_active']
    search_fields = ['question', 'answer']
    filter_horizontal = ['cancer_types']
    readonly_fields = ['helpful_count', 'not_helpful_count', 'views', 'created_at', 'updated_at']


@admin.register(AwarenessArticle)
class AwarenessArticleAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'author', 'is_published', 'is_featured', 'views', 'created_at']
    list_filter = ['category', 'is_published', 'is_featured']
    search_fields = ['title', 'content', 'excerpt']
    filter_horizontal = ['cancer_types']
    readonly_fields = ['views', 'shares', 'created_at', 'updated_at', 'published_at']
    prepopulated_fields = {'slug': ['title']}


# Register other models
admin.site.register(Symptom)
admin.site.register(RiskFactor)
admin.site.register(Treatment)
admin.site.register(PreventionMethod)
admin.site.register(CancerStatistics)
admin.site.register(Reaction)
admin.site.register(SavedArticle)
admin.site.register(CommentReport)
admin.site.register(Notification)
admin.site.register(ArticleComment)