import os
import django

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from courses.models import Course, Lesson, Quiz, Question, Choice, Assignment

def ensure_interactive_elements():
    print("Ensuring all lessons have quizzes and assignments...")
    
    lessons = Lesson.objects.all()
    
    for lesson in lessons:
        # Check Quiz
        if not lesson.quizzes.exists():
            quiz = Quiz.objects.create(
                course=lesson.course,
                lesson=lesson,
                title=f"Knowledge Check: {lesson.title}",
                description=f"Assessment for {lesson.title}"
            )
            # Add a generic question
            q = Question.objects.create(quiz=quiz, text=f"What is the primary concept discussed in '{lesson.title}'?")
            Choice.objects.create(question=q, text="The core methodology", is_correct=True)
            Choice.objects.create(question=q, text="An unrelated topic", is_correct=False)
            Choice.objects.create(question=q, text="A minor detail", is_correct=False)
            print(f"  Added quiz to: {lesson.title}")
            
        # Check Assignment
        if not lesson.assignments.exists():
            Assignment.objects.create(
                lesson=lesson,
                title=f"Practical Task: {lesson.title}",
                description=f"Apply the concepts from '{lesson.title}' in a real-world scenario. Create a brief report or implementation plan based on the lesson content.",
                points=100
            )
            print(f"  Added assignment to: {lesson.title}")

if __name__ == "__main__":
    ensure_interactive_elements()
    print("All lessons now have quizzes and assignments!")
