from django import forms
from .models import CancerType, Category, Symptom, RiskFactor, Treatment, PreventionMethod
from ckeditor.widgets import CKEditorWidget


class CancerTypeForm(forms.ModelForm):
    overview = forms.CharField(widget=CKEditorWidget())
    detailed_description = forms.CharField(widget=CKEditorWidget())

    class Meta:
        model = CancerType
        fields = [
            'name', 'category', 'overview', 'detailed_description',
            'symptoms', 'risk_factors', 'treatments', 'prevention_methods',
            'incidence_rate', 'survival_rate_1_year', 'survival_rate_5_year',
            'survival_rate_10_year', 'mortality_rate', 'age_groups_affected',
            'gender_affected', 'most_common_age', 'featured_image',
            'research_articles', 'external_links', 'status', 'is_featured'
        ]
        widgets = {
            'symptoms': forms.CheckboxSelectMultiple(),
            'risk_factors': forms.CheckboxSelectMultiple(),
            'treatments': forms.CheckboxSelectMultiple(),
            'prevention_methods': forms.CheckboxSelectMultiple(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['symptoms'].queryset = Symptom.objects.all()
        self.fields['risk_factors'].queryset = RiskFactor.objects.all()
        self.fields['treatments'].queryset = Treatment.objects.all()
        self.fields['prevention_methods'].queryset = PreventionMethod.objects.all()


class CancerSearchForm(forms.Form):
    query = forms.CharField(required=False, widget=forms.TextInput(attrs={
        'placeholder': 'Search by cancer type, symptoms, etc.',
        'class': 'form-control'
    }))
    category = forms.ModelChoiceField(
        queryset=Category.objects.all(),
        required=False,
        empty_label="All Categories"
    )
    severity = forms.ChoiceField(
        choices=[('', 'All Severities')] + CancerType.SEVERITY_LEVELS,
        required=False
    )
    gender = forms.ChoiceField(
        choices=[('', 'All Genders')] + CancerType.GENDER_CHOICES,
        required=False
    )

    def filter_queryset(self, queryset):
        data = self.cleaned_data
        if data.get('query'):
            queryset = queryset.filter(name__icontains=data['query'])
        if data.get('category'):
            queryset = queryset.filter(category=data['category'])
        if data.get('severity'):
            queryset = queryset.filter(severity_level=data['severity'])
        if data.get('gender'):
            queryset = queryset.filter(gender_affected=data['gender'])
        return queryset