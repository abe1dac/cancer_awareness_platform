from django import forms
from .models import Comment, Reaction, SavedArticle, CommentReport


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Add a comment...',
                'class': 'form-control'
            })
        }


class ReactionForm(forms.Form):
    REACTION_CHOICES = [
        ('helpful', '👍 Helpful'),
        ('informative', 'ℹ️ Informative'),
        ('thankful', '🙏 Thankful'),
        ('inspiring', '✨ Inspiring'),
        ('sad', '😢 Sad'),
        ('worried', '😟 Worried'),
    ]

    reaction_type = forms.ChoiceField(
        choices=REACTION_CHOICES,
        widget=forms.RadioSelect
    )


class SavedArticleForm(forms.ModelForm):
    class Meta:
        model = SavedArticle
        fields = ['collection', 'notes']
        widgets = {
            'collection': forms.TextInput(attrs={
                'placeholder': 'e.g., For Family Member, Prevention Tips',
                'class': 'form-control'
            }),
            'notes': forms.Textarea(attrs={
                'rows': 2,
                'placeholder': 'Add personal notes...',
                'class': 'form-control'
            })
        }


class CommentReportForm(forms.ModelForm):
    class Meta:
        model = CommentReport
        fields = ['reason', 'description']
        widgets = {
            'reason': forms.Select(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Please provide details about the issue...',
                'class': 'form-control'
            })
        }