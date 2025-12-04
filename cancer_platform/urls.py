from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views
from users import views as user_views
from cancer_info import views as cancer_views

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Authentication URLs
    path('register/', user_views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='users/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    
    # Password Reset URLs
    path('password-reset/', 
         auth_views.PasswordResetView.as_view(template_name='users/password_reset.html'),
         name='password_reset'),
    path('password-reset/done/',
         auth_views.PasswordResetDoneView.as_view(template_name='users/password_reset_done.html'),
         name='password_reset_done'),
    path('password-reset-confirm/<uidb64>/<token>/',
         auth_views.PasswordResetConfirmView.as_view(template_name='users/password_reset_confirm.html'),
         name='password_reset_confirm'),
    path('password-reset-complete/',
         auth_views.PasswordResetCompleteView.as_view(template_name='users/password_reset_complete.html'),
         name='password_reset_complete'),
    
    # Profile URLs
    path('profile/', user_views.profile, name='profile'),
    path('profile/update/', user_views.profile_update, name='profile_update'),
    path('profile/doctor/', user_views.doctor_profile, name='doctor_profile'),
    path('profile/<str:username>/', user_views.public_profile, name='public_profile'),
    
    # Cancer Information URLs
    path('', cancer_views.CancerTypeListView.as_view(), name='home'),
    path('cancer/', cancer_views.CancerTypeListView.as_view(), name='cancer_list'),
    path('cancer/create/', cancer_views.cancer_type_create, name='cancer_create'),
    path('cancer/<slug:slug>/', cancer_views.CancerTypeDetailView.as_view(), name='cancer_detail'),
    path('cancer/<slug:slug>/edit/', cancer_views.cancer_type_update, name='cancer_update'),
    path('cancer/<slug:slug>/delete/', cancer_views.cancer_type_delete, name='cancer_delete'),
    
    # Interaction URLs
    path('cancer/<slug:slug>/react/', cancer_views.add_reaction, name='add_reaction'),
    path('cancer/<slug:slug>/react/remove/', cancer_views.remove_reaction, name='remove_reaction'),
    path('cancer/<slug:slug>/comment/', cancer_views.add_comment, name='add_comment'),
    path('cancer/<slug:slug>/comment/<int:comment_id>/reply/', cancer_views.reply_comment, name='reply_comment'),
    path('cancer/<slug:slug>/comment/<int:comment_id>/verify/', cancer_views.verify_comment, name='verify_comment'),
    path('cancer/<slug:slug>/save/', cancer_views.save_article, name='save_article'),
    path('cancer/<slug:slug>/unsave/', cancer_views.unsave_article, name='unsave_article'),
    
    # Saved Articles
    path('saved/', include('interactions.urls')),
    
    # Resources
    path('resources/', include('resources.urls')),
    
    # Statistics
    path('statistics/', cancer_views.statistics_dashboard, name='statistics_dashboard'),
    
    # Dashboard
    path('dashboard/', include('analytics.urls')),
    
    # API URLs
    path('api/', include('api.urls')),
    
    # CKEditor
    path('ckeditor/', include('ckeditor_uploader.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)