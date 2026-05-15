import os
import django
from django.db import transaction
from django.utils.text import slugify

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth.models import User
from courses.models import Course, Lesson, Resource, Assignment, Quiz, Question, Choice

def duplicate_course(course, target_instructor):
    # Check if a course with this title already exists for this instructor
    new_slug = f"{course.slug}-{target_instructor.username}"
    if Course.objects.filter(slug=new_slug).exists():
        print(f"Skipping {course.title} for {target_instructor.username} (already exists)")
        return None

    # Clone the course
    new_course = Course.objects.get(pk=course.pk)
    new_course.pk = None
    new_course.instructor = target_instructor
    new_course.slug = new_slug
    new_course.save()

    # Clone lessons
    for lesson in course.lessons.all():
        new_lesson = Lesson.objects.get(pk=lesson.pk)
        new_lesson.pk = None
        new_lesson.course = new_course
        new_lesson.save()

        # Clone resources
        for resource in lesson.resources.all():
            new_resource = Resource.objects.get(pk=resource.pk)
            new_resource.pk = None
            new_resource.lesson = new_lesson
            new_resource.save()

        # Clone assignments
        for assignment in lesson.assignments.all():
            new_assignment = Assignment.objects.get(pk=assignment.pk)
            new_assignment.pk = None
            new_assignment.lesson = new_lesson
            new_assignment.save()

        # Clone quizzes
        for quiz in lesson.quizzes.all():
            new_quiz = Quiz.objects.get(pk=quiz.pk)
            new_quiz.pk = None
            new_quiz.course = new_course
            new_quiz.lesson = new_lesson
            new_quiz.save()

            # Clone questions
            for question in quiz.questions.all():
                new_question = Question.objects.get(pk=question.pk)
                new_question.pk = None
                new_question.quiz = new_quiz
                new_question.save()

                # Clone choices
                for choice in question.choices.all():
                    new_choice = Choice.objects.get(pk=choice.pk)
                    new_choice.pk = None
                    new_choice.question = new_question
                    new_choice.save()

    # Also clone quizzes that are linked only to the course, not a specific lesson
    for quiz in course.quizzes.filter(lesson__isnull=True):
        new_quiz = Quiz.objects.get(pk=quiz.pk)
        new_quiz.pk = None
        new_quiz.course = new_course
        new_quiz.save()

        # Clone questions and choices for these quizzes too
        for question in quiz.questions.all():
            new_question = Question.objects.get(pk=question.pk)
            new_question.pk = None
            new_question.quiz = new_quiz
            new_question.save()

            for choice in question.choices.all():
                new_choice = Choice.objects.get(pk=choice.pk)
                new_choice.pk = None
                new_choice.question = new_question
                new_choice.save()

    return new_course

def main():
    source_usernames = ['admin', 'master_instructor']
    target_usernames = ['dr_chen', 'm_thorne', 'elara_vane', 'alex_rivera', 'sophia_lee']

    try:
        source_instructors = User.objects.filter(username__in=source_usernames)
        target_instructors = User.objects.filter(username__in=target_usernames)

        if not source_instructors.exists():
            print("Source instructors not found.")
            return

        if not target_instructors.exists():
            print("Target instructors not found.")
            return

        courses_to_copy = Course.objects.filter(instructor__in=source_instructors)
        print(f"Found {courses_to_copy.count()} courses to copy.")

        with transaction.atomic():
            for target_instructor in target_instructors:
                print(f"Copying courses to {target_instructor.username}...")
                for course in courses_to_copy:
                    duplicate_course(course, target_instructor)
        
        print("Successfully copied all courses.")

    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()
