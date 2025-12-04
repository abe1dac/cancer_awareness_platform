from django.core.management.base import BaseCommand
from cancer_info.models import Category, Symptom, RiskFactor, Treatment, PreventionMethod
from users.models import User, DoctorProfile
from cancer_info.models import CancerType
from django.utils.text import slugify
from django.utils import timezone


class Command(BaseCommand):
    help = 'Populates the database with initial cancer data'

    def handle(self, *args, **kwargs):
        self.stdout.write('Populating database with initial data...')

        # Create categories
        categories = [
            ('Carcinoma', 'Cancers that start in epithelial cells'),
            ('Sarcoma', 'Cancers that start in bone, cartilage, fat, muscle, or other connective tissues'),
            ('Leukemia', 'Cancers that start in blood-forming tissue such as bone marrow'),
            ('Lymphoma', 'Cancers that start in cells of the immune system'),
            ('Melanoma', 'Cancers that start in cells that become melanocytes'),
            ('Central Nervous System', 'Cancers that start in tissues of the brain and spinal cord'),
        ]

        for name, description in categories:
            Category.objects.get_or_create(
                name=name,
                defaults={'description': description}
            )

        self.stdout.write(self.style.SUCCESS('Created categories'))

        # Create common symptoms
        symptoms = [
            ('Unexplained weight loss', 'moderate', 'General'),
            ('Fatigue', 'mild', 'General'),
            ('Fever', 'moderate', 'General'),
            ('Pain', 'moderate', 'General'),
            ('Skin changes', 'moderate', 'Dermatological'),
            ('Changes in bowel habits', 'moderate', 'Gastrointestinal'),
            ('Persistent cough', 'moderate', 'Respiratory'),
            ('Difficulty swallowing', 'severe', 'Gastrointestinal'),
            ('Lumps or thickening', 'severe', 'General'),
            ('Unexplained bleeding', 'emergency', 'Hematological'),
        ]

        for name, severity, body_system in symptoms:
            Symptom.objects.get_or_create(
                name=name,
                defaults={
                    'severity_level': severity,
                    'body_system': body_system
                }
            )

        self.stdout.write(self.style.SUCCESS('Created symptoms'))

        # Create risk factors
        risk_factors = [
            ('Tobacco use', 'high', True),
            ('Alcohol consumption', 'moderate', True),
            ('Unhealthy diet', 'moderate', True),
            ('Physical inactivity', 'moderate', True),
            ('Obesity', 'high', True),
            ('UV radiation exposure', 'high', True),
            ('Family history', 'high', False),
            ('Age', 'high', False),
            ('Chronic inflammation', 'moderate', False),
            ('Certain infections', 'moderate', True),
        ]

        for name, risk_level, is_modifiable in risk_factors:
            RiskFactor.objects.get_or_create(
                name=name,
                defaults={
                    'risk_level': risk_level,
                    'is_modifiable': is_modifiable
                }
            )

        self.stdout.write(self.style.SUCCESS('Created risk factors'))

        # Create treatments
        treatments = [
            ('Surgery', 'surgery', 'Surgical removal of cancerous tissue'),
            ('Radiation Therapy', 'radiation', 'Using high-energy radiation to kill cancer cells'),
            ('Chemotherapy', 'chemotherapy', 'Using drugs to kill cancer cells'),
            ('Immunotherapy', 'immunotherapy', 'Boosting immune system to fight cancer'),
            ('Targeted Therapy', 'targeted', 'Targeting specific cancer cell molecules'),
            ('Hormone Therapy', 'hormone', 'Blocking hormones that fuel cancer growth'),
        ]

        for name, treatment_type, description in treatments:
            Treatment.objects.get_or_create(
                name=name,
                treatment_type=treatment_type,
                defaults={'description': description}
            )

        self.stdout.write(self.style.SUCCESS('Created treatments'))

        # Create prevention methods
        prevention_methods = [
            ('Regular exercise', 'high', 'moderate'),
            ('Healthy diet', 'high', 'easy'),
            ('Smoking cessation', 'very_high', 'difficult'),
            ('Limited alcohol consumption', 'high', 'moderate'),
            ('Sun protection', 'high', 'easy'),
            ('Regular screening', 'very_high', 'easy'),
            ('Vaccination', 'very_high', 'easy'),
            ('Maintain healthy weight', 'high', 'moderate'),
        ]

        for name, effectiveness, difficulty in prevention_methods:
            PreventionMethod.objects.get_or_create(
                name=name,
                defaults={
                    'effectiveness': effectiveness,
                    'difficulty': difficulty
                }
            )

        self.stdout.write(self.style.SUCCESS('Created prevention methods'))

        # Create sample cancer types if none exist
        if not CancerType.objects.exists():
            self.stdout.write('Creating sample cancer types...')

            # Get or create admin user
            admin_user, created = User.objects.get_or_create(
                username='admin',
                defaults={
                    'email': 'admin@cancerawareness.com',
                    'user_type': 'admin',
                    'is_staff': True,
                    'is_superuser': True
                }
            )
            if created:
                admin_user.set_password('admin123')
                admin_user.save()

            # Get or create doctor user
            doctor_user, created = User.objects.get_or_create(
                username='dr_smith',
                defaults={
                    'email': 'dr.smith@cancerawareness.com',
                    'user_type': 'doctor',
                    'first_name': 'John',
                    'last_name': 'Smith'
                }
            )
            if created:
                doctor_user.set_password('doctor123')
                doctor_user.save()

                # Create doctor profile
                DoctorProfile.objects.create(
                    user=doctor_user,
                    medical_license_number='MED123456',
                    specialization='Oncology',
                    hospital_affiliation='City General Hospital',
                    years_of_experience=15,
                    medical_school='Harvard Medical School',
                    graduation_year=2005,
                    board_certified=True,
                    is_verified=True
                )

            # Sample cancer types
            sample_cancers = [
                {
                    'name': 'Breast Cancer',
                    'category': 'Carcinoma',
                    'overview': 'Breast cancer is cancer that forms in the cells of the breasts.',
                    'detailed_description': 'Breast cancer is the most common invasive cancer in women...',
                    'symptoms': ['Lumps or thickening', 'Unexplained weight loss', 'Fatigue'],
                    'risk_factors': ['Family history', 'Age', 'Obesity'],
                    'treatments': ['Surgery', 'Chemotherapy', 'Radiation Therapy'],
                    'prevention_methods': ['Regular exercise', 'Healthy diet', 'Regular screening'],
                    'incidence_rate': 126.9,
                    'survival_rate_5_year': 90.3,
                    'gender_affected': 'female',
                    'most_common_age': '50-70 years'
                },
                {
                    'name': 'Lung Cancer',
                    'category': 'Carcinoma',
                    'overview': 'Lung cancer is a type of cancer that begins in the lungs.',
                    'detailed_description': 'Lung cancer is the leading cause of cancer deaths worldwide...',
                    'symptoms': ['Persistent cough', 'Unexplained weight loss', 'Difficulty swallowing'],
                    'risk_factors': ['Tobacco use', 'Alcohol consumption', 'Family history'],
                    'treatments': ['Surgery', 'Chemotherapy', 'Targeted Therapy'],
                    'prevention_methods': ['Smoking cessation', 'Limited alcohol consumption', 'Regular exercise'],
                    'incidence_rate': 54.2,
                    'survival_rate_5_year': 22.9,
                    'gender_affected': 'both',
                    'most_common_age': '65+ years'
                },
                {
                    'name': 'Prostate Cancer',
                    'category': 'Carcinoma',
                    'overview': 'Prostate cancer is cancer that occurs in the prostate gland.',
                    'detailed_description': 'Prostate cancer is one of the most common types of cancer in men...',
                    'symptoms': ['Difficulty urinating', 'Pain', 'Fatigue'],
                    'risk_factors': ['Age', 'Family history', 'Obesity'],
                    'treatments': ['Surgery', 'Radiation Therapy', 'Hormone Therapy'],
                    'prevention_methods': ['Healthy diet', 'Regular exercise', 'Maintain healthy weight'],
                    'incidence_rate': 119.9,
                    'survival_rate_5_year': 98.2,
                    'gender_affected': 'male',
                    'most_common_age': '65+ years'
                }
            ]

            for cancer_data in sample_cancers:
                category = Category.objects.get(name=cancer_data['category'])

                cancer = CancerType.objects.create(
                    name=cancer_data['name'],
                    slug=slugify(cancer_data['name']),
                    category=category,
                    overview=cancer_data['overview'],
                    detailed_description=cancer_data['detailed_description'],
                    incidence_rate=cancer_data['incidence_rate'],
                    survival_rate_5_year=cancer_data['survival_rate_5_year'],
                    gender_affected=cancer_data['gender_affected'],
                    most_common_age=cancer_data['most_common_age'],
                    author=doctor_user,
                    status='published',
                    published_at=timezone.now()
                )

                # Add many-to-many relationships
                cancer.symptoms.set(Symptom.objects.filter(name__in=cancer_data['symptoms']))
                cancer.risk_factors.set(RiskFactor.objects.filter(name__in=cancer_data['risk_factors']))
                cancer.treatments.set(Treatment.objects.filter(name__in=cancer_data['treatments']))
                cancer.prevention_methods.set(
                    PreventionMethod.objects.filter(name__in=cancer_data['prevention_methods']))

                self.stdout.write(self.style.SUCCESS(f'Created {cancer.name}'))

        self.stdout.write(self.style.SUCCESS('Database population complete!'))