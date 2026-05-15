import os
import django
from django.utils import timezone

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from courses.models import Course, Lesson, Resource, Assignment

def populate():
    lessons = Lesson.objects.all()
    print(f"Adding resources and assignments to {lessons.count()} lessons...")
    
    # We will use the sample files created via CLI
    RESOURCE_FILE = 'lesson_resources/sample_note.pdf'
    ASSIGNMENT_FILE = 'assignments/sample_assignment.pdf'
    
    count = 0
    for lesson in lessons:
        # 1. Add PDF Resource
        Resource.objects.get_or_create(
            lesson=lesson,
            title=f"Lecture Notes - {lesson.title}",
            defaults={
                'file': RESOURCE_FILE,
                'resource_type': 'pdf'
            }
        )
        
        # 2. Add Assignment (one for every 2 lessons to not overwhelm)
        if lesson.order % 2 == 0:
            Assignment.objects.get_or_create(
                lesson=lesson,
                title=f"Assignment: {lesson.title} Practice",
                defaults={
                    'description': f"Please complete the exercises described in the attached PDF for {lesson.title}.",
                    'file': ASSIGNMENT_FILE,
                    'due_date': timezone.now() + timezone.timedelta(days=7),
                    'points': 50
                }
            )
        
        count += 1
        if count % 10 == 0:
            print(f"Processed {count} lessons...")

    print("Population complete!")

if __name__ == '__main__':
    populate()
