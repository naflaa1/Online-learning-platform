from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from accounts.models import Profile
from courses.models import Course

class Command(BaseCommand):
    help = 'Seeds expert instructors and features courses'

    def handle(self, *args, **options):
        experts = [
            {
                'username': 'dr_chen',
                'first_name': 'Sarah',
                'last_name': 'Chen',
                'bio': 'PhD in Artificial Intelligence with 10+ years of research and industry experience at leading tech firms.',
                'expertise': 'Artificial Intelligence',
            },
            {
                'username': 'm_thorne',
                'first_name': 'Marcus',
                'last_name': 'Thorne',
                'bio': 'Financial analyst and venture capitalist specialized in emerging markets and digital banking.',
                'expertise': 'Finance & Fintech',
            },
            {
                'username': 'elara_vane',
                'first_name': 'Elara',
                'last_name': 'Vane',
                'bio': 'Award-winning UI/UX designer who has shaped the digital identity of multiple Fortune 500 companies.',
                'expertise': 'Digital Design',
            },
            {
                'username': 'alex_rivera',
                'first_name': 'Alex',
                'last_name': 'Rivera',
                'bio': 'Digital Marketing Strategist who has managed $100M+ in ad spend for global retail brands.',
                'expertise': 'Marketing',
            },
            {
                'username': 'sophia_lee',
                'first_name': 'Sophia',
                'last_name': 'Lee',
                'bio': 'Leadership coach and former COO of a Silicon Valley unicorn, specializing in team scaling.',
                'expertise': 'Management',
            }
        ]

        for data in experts:
            user, created = User.objects.get_or_create(
                username=data['username'],
                defaults={
                    'first_name': data['first_name'],
                    'last_name': data['last_name'],
                    'email': f"{data['username']}@example.com"
                }
            )
            if created:
                user.set_password('expert123')
                user.save()
            
            profile, _ = Profile.objects.get_or_create(user=user)
            profile.role = 'instructor'
            profile.is_expert = True
            profile.bio = data['bio']
            profile.expertise_area = data['expertise']
            profile.save()
            
            self.stdout.write(self.style.SUCCESS(f"Seeded Expert: {data['first_name']} {data['last_name']}"))

        # Feature some courses with high-quality images
        Course.objects.all().update(is_featured=False)
        
        top_courses = Course.objects.all().order_by('?')[:6]
        for i, course in enumerate(top_courses):
            course.is_featured = True
            
            course.save()
            self.stdout.write(self.style.SUCCESS(f"Featured & Diversified: {course.title}"))
