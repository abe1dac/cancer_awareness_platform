from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count, Q, Avg
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy
from django.http import JsonResponse
from .models import CancerType, Category, CancerStatistics
from .forms import CancerTypeForm, CancerSearchForm
from interactions.models import Reaction, Comment, SavedArticle
from interactions.forms import CommentForm, ReactionForm, SavedArticleForm
import json


def is_doctor(user):
    return user.is_authenticated and user.user_type == 'doctor'


class CancerTypeListView(ListView):
    model = CancerType
    template_name = 'cancer_info/cancer_list.html'
    context_object_name = 'cancer_types'
    paginate_by = 12

    def get_queryset(self):
        queryset = CancerType.objects.filter(status='published').select_related(
            'category', 'author'
        ).prefetch_related('symptoms', 'treatments')

        # Filtering
        form = CancerSearchForm(self.request.GET)
        if form.is_valid():
            queryset = form.filter_queryset(queryset)

        # Sorting
        sort = self.request.GET.get('sort', 'name')
        if sort == 'views':
            queryset = queryset.order_by('-views')
        elif sort == 'recent':
            queryset = queryset.order_by('-published_at')
        else:
            queryset = queryset.order_by('name')

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_form'] = CancerSearchForm(self.request.GET)
        context['categories'] = Category.objects.all()
        context['sort_options'] = [
            ('name', 'Name A-Z'),
            ('-name', 'Name Z-A'),
            ('views', 'Most Viewed'),
            ('recent', 'Most Recent'),
        ]
        return context


class CancerTypeDetailView(DetailView):
    model = CancerType
    template_name = 'cancer_info/cancer_detail.html'
    context_object_name = 'cancer_type'

    def get_object(self):
        obj = get_object_or_404(
            CancerType.objects.select_related('category', 'author'),
            slug=self.kwargs['slug']
        )

        # Increment view count
        if obj.is_published:
            CancerType.objects.filter(pk=obj.pk).update(views=models.F('views') + 1)
            obj.views += 1

        return obj

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        cancer_type = self.object

        # Add forms
        context['comment_form'] = CommentForm()
        context['reaction_form'] = ReactionForm()

        # Check if user has saved this article
        if self.request.user.is_authenticated:
            context['is_saved'] = SavedArticle.objects.filter(
                user=self.request.user,
                cancer_type=cancer_type
            ).exists()

        # Get user's reaction if exists
        if self.request.user.is_authenticated:
            try:
                context['user_reaction'] = Reaction.objects.get(
                    user=self.request.user,
                    cancer_type=cancer_type
                )
            except Reaction.DoesNotExist:
                context['user_reaction'] = None

        # Get comments
        comments = cancer_type.comments.filter(
            parent__isnull=True,
            is_approved=True
        ).select_related('user').prefetch_related('replies')
        context['comments'] = comments

        # Get reaction counts
        reaction_counts = Reaction.objects.filter(
            cancer_type=cancer_type
        ).values('reaction_type').annotate(count=Count('reaction_type'))
        context['reaction_counts'] = {
            r['reaction_type']: r['count'] for r in reaction_counts
        }

        # Get related cancers
        context['related_cancers'] = cancer_type.get_related_cancers()

        # Get statistics if available
        try:
            context['statistics'] = cancer_type.stats
        except CancerStatistics.DoesNotExist:
            context['statistics'] = None

        return context


@login_required
@user_passes_test(is_doctor)
def cancer_type_create(request):
    if request.method == 'POST':
        form = CancerTypeForm(request.POST, request.FILES)
        if form.is_valid():
            cancer_type = form.save(commit=False)
            cancer_type.author = request.user
            cancer_type.save()
            form.save_m2m()  # Save many-to-many relationships

            # Update doctor's post count
            if hasattr(request.user, 'doctor_profile'):
                request.user.doctor_profile.total_posts += 1
                request.user.doctor_profile.save()

            messages.success(request, 'Cancer information created successfully!')

            # Send notifications to users interested in this category
            if cancer_type.status == 'published':
                from interactions.utils import send_new_cancer_notification
                send_new_cancer_notification(cancer_type)

            return redirect(cancer_type.get_absolute_url())
    else:
        form = CancerTypeForm()

    return render(request, 'cancer_info/cancer_form.html', {'form': form})


@login_required
@user_passes_test(is_doctor)
def cancer_type_update(request, slug):
    cancer_type = get_object_or_404(CancerType, slug=slug, author=request.user)

    if request.method == 'POST':
        form = CancerTypeForm(request.POST, request.FILES, instance=cancer_type)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cancer information updated successfully!')
            return redirect(cancer_type.get_absolute_url())
    else:
        form = CancerTypeForm(instance=cancer_type)

    return render(request, 'cancer_info/cancer_form.html', {'form': form, 'cancer_type': cancer_type})


@login_required
@user_passes_test(is_doctor)
def cancer_type_delete(request, slug):
    cancer_type = get_object_or_404(CancerType, slug=slug, author=request.user)

    if request.method == 'POST':
        cancer_type.status = 'archived'
        cancer_type.save()
        messages.success(request, 'Cancer information archived successfully!')
        return redirect('cancer_list')

    return render(request, 'cancer_info/cancer_confirm_delete.html', {'cancer_type': cancer_type})


@login_required
def add_reaction(request, slug):
    cancer_type = get_object_or_404(CancerType, slug=slug)

    if request.method == 'POST':
        form = ReactionForm(request.POST)
        if form.is_valid():
            reaction_type = form.cleaned_data['reaction_type']

            # Remove existing reaction if exists
            Reaction.objects.filter(user=request.user, cancer_type=cancer_type).delete()

            # Create new reaction
            Reaction.objects.create(
                user=request.user,
                cancer_type=cancer_type,
                reaction_type=reaction_type
            )

            # Update doctor's reaction count
            if cancer_type.author.is_doctor and hasattr(cancer_type.author, 'doctor_profile'):
                cancer_type.author.doctor_profile.total_reactions += 1
                cancer_type.author.doctor_profile.save()

            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                reaction_counts = Reaction.objects.filter(
                    cancer_type=cancer_type
                ).values('reaction_type').annotate(count=Count('reaction_type'))

                counts = {r['reaction_type']: r['count'] for r in reaction_counts}
                return JsonResponse({
                    'success': True,
                    'counts': counts,
                    'user_reaction': reaction_type
                })

    return redirect(cancer_type.get_absolute_url())


@login_required
def remove_reaction(request, slug):
    cancer_type = get_object_or_404(CancerType, slug=slug)

    Reaction.objects.filter(user=request.user, cancer_type=cancer_type).delete()

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        reaction_counts = Reaction.objects.filter(
            cancer_type=cancer_type
        ).values('reaction_type').annotate(count=Count('reaction_type'))

        counts = {r['reaction_type']: r['count'] for r in reaction_counts}
        return JsonResponse({
            'success': True,
            'counts': counts,
            'user_reaction': None
        })

    return redirect(cancer_type.get_absolute_url())


@login_required
def add_comment(request, slug):
    cancer_type = get_object_or_404(CancerType, slug=slug)

    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.user = request.user
            comment.cancer_type = cancer_type
            comment.save()

            # Update doctor's comment count
            if cancer_type.author.is_doctor and hasattr(cancer_type.author, 'doctor_profile'):
                cancer_type.author.doctor_profile.total_comments += 1
                cancer_type.author.doctor_profile.save()

            # Create notification for cancer type author
            if request.user != cancer_type.author:
                from interactions.models import Notification
                Notification.objects.create(
                    user=cancer_type.author,
                    notification_type='new_comment',
                    title=f'New Comment on {cancer_type.name}',
                    message=f'{request.user.username} commented on your post about {cancer_type.name}',
                    cancer_type=cancer_type,
                    comment=comment,
                    actor=request.user
                )

            messages.success(request, 'Comment added successfully!')

    return redirect(cancer_type.get_absolute_url() + '#comments')


@login_required
def reply_comment(request, slug, comment_id):
    cancer_type = get_object_or_404(CancerType, slug=slug)
    parent_comment = get_object_or_404(Comment, id=comment_id, cancer_type=cancer_type)

    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.user = request.user
            comment.cancer_type = cancer_type
            comment.parent = parent_comment
            comment.save()

            # Create notification for parent comment author
            if request.user != parent_comment.user:
                from interactions.models import Notification
                Notification.objects.create(
                    user=parent_comment.user,
                    notification_type='comment_reply',
                    title=f'Reply to Your Comment on {cancer_type.name}',
                    message=f'{request.user.username} replied to your comment on {cancer_type.name}',
                    cancer_type=cancer_type,
                    comment=comment,
                    actor=request.user
                )

            messages.success(request, 'Reply added successfully!')

    return redirect(cancer_type.get_absolute_url() + f'#comment-{comment_id}')


@login_required
@user_passes_test(is_doctor)
def verify_comment(request, slug, comment_id):
    cancer_type = get_object_or_404(CancerType, slug=slug)
    comment = get_object_or_404(Comment, id=comment_id, cancer_type=cancer_type)

    if request.user == cancer_type.author or request.user.user_type == 'admin':
        comment.is_verified = True
        comment.verified_by = request.user
        from django.utils import timezone
        comment.verified_at = timezone.now()
        comment.save()

        # Create notification for comment author
        if request.user != comment.user:
            from interactions.models import Notification
            Notification.objects.create(
                user=comment.user,
                notification_type='comment_verified',
                title=f'Your Comment was Verified',
                message=f'Dr. {request.user.username} verified your comment on {cancer_type.name}',
                cancer_type=cancer_type,
                comment=comment,
                actor=request.user
            )

        messages.success(request, 'Comment verified successfully!')

    return redirect(cancer_type.get_absolute_url() + f'#comment-{comment_id}')


@login_required
def save_article(request, slug):
    cancer_type = get_object_or_404(CancerType, slug=slug)

    if request.method == 'POST':
        form = SavedArticleForm(request.POST)
        if form.is_valid():
            saved_article, created = SavedArticle.objects.get_or_create(
                user=request.user,
                cancer_type=cancer_type,
                defaults=form.cleaned_data
            )

            if not created:
                saved_article.collection = form.cleaned_data['collection']
                saved_article.notes = form.cleaned_data['notes']
                saved_article.save()

            messages.success(request, 'Article saved successfully!')

    return redirect(cancer_type.get_absolute_url())


@login_required
def unsave_article(request, slug):
    cancer_type = get_object_or_404(CancerType, slug=slug)

    SavedArticle.objects.filter(user=request.user, cancer_type=cancer_type).delete()
    messages.success(request, 'Article removed from saved list.')

    return redirect(cancer_type.get_absolute_url())


def statistics_dashboard(request):
    # Get overall statistics
    total_cancer_types = CancerType.objects.filter(status='published').count()
    total_comments = Comment.objects.count()
    total_reactions = Reaction.objects.count()

    # Get most common cancer types by views
    popular_cancers = CancerType.objects.filter(
        status='published'
    ).order_by('-views')[:10]

    # Get survival rate statistics
    survival_stats = CancerType.objects.filter(
        status='published',
        survival_rate_5_year__isnull=False
    ).order_by('-survival_rate_5_year')[:10]

    # Get gender distribution
    gender_distribution = CancerType.objects.filter(
        status='published'
    ).values('gender_affected').annotate(count=Count('gender_affected'))

    context = {
        'total_cancer_types': total_cancer_types,
        'total_comments': total_comments,
        'total_reactions': total_reactions,
        'popular_cancers': popular_cancers,
        'survival_stats': survival_stats,
        'gender_distribution': gender_distribution,
    }

    return render(request, 'cancer_info/statistics_dashboard.html', context)