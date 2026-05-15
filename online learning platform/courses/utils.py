from .models import Progress, Lesson, QuizAttempt, Certificate
from django.utils import timezone
import uuid


def calculate_progress(student, course):
    total_lessons = course.total_lessons()
    if total_lessons == 0:
        return 0
    completed = count_completed_lessons(student, course)
    return int((completed / total_lessons) * 100)


def count_completed_lessons(student, course):
    completed = 0
    for lesson in course.lessons.all():
        if Progress.objects.filter(student=student, lesson=lesson, completed=True).exists():
            completed += 1
    return completed


def calculate_quiz_score(quiz, answers):
    correct = 0
    questions = quiz.questions.all()
    total = questions.count()
    if total == 0:
        return 0
    for question in questions:
        user_answer = answers.get(str(question.id))
        if not user_answer:
            continue
            
        if question.question_type in ['mcq', 'tf']:
            choice = question.choices.filter(id=user_answer).first()
            if choice and choice.is_correct:
                correct += 1
        elif question.question_type in ['fib', 'sa']:
            # Compare text (case-insensitive, trimmed)
            correct_choice = question.choices.filter(is_correct=True).first()
            if correct_choice:
                if user_answer.strip().lower() == correct_choice.text.strip().lower():
                    correct += 1
                    
    return int((correct / total) * 100)


def check_quiz_pass(score, quiz):
    return score >= quiz.passing_score


def check_certificate_eligibility(student, course):
    has_completed_all = calculate_progress(student, course) == 100
    has_passed_quiz = course.quizzes.exists() and any(
        QuizAttempt.objects.filter(quiz=q, student=student, passed=True).exists()
        for q in course.quizzes.all()
    )
    no_quiz_required = not course.quizzes.exists()
    return has_completed_all and (has_passed_quiz or no_quiz_required)


def generate_certificate(student, course):
    if not check_certificate_eligibility(student, course):
        return None
    cert_id = f"CERT-{uuid.uuid4().hex[:12].upper()}"
    cert = Certificate.objects.create(
        student=student,
        course=course,
        certificate_id=cert_id,
    )
    return cert


def get_next_lesson(student, course):
    for lesson in course.lessons.all():
        if not Progress.objects.filter(student=student, lesson=lesson, completed=True).exists():
            return lesson
    return None
