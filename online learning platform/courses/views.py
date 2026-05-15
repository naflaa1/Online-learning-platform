from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Avg, Count, Sum
from payments.models import Payment
from django.utils import timezone
from .models import (
    Course, Lesson, Enrollment, Progress, Quiz, Question, Choice, 
    QuizAttempt, Review, Certificate, Resource, Assignment, AssignmentSubmission,
    Category, LiveSession, LiveSessionRegistration
)
from accounts.models import Profile
from .forms import CourseForm, LessonForm, ReviewForm, AssignmentSubmissionForm, LiveSessionForm
from courses.utils import (
    calculate_progress, calculate_quiz_score,
    check_quiz_pass, check_certificate_eligibility, generate_certificate
)


def course_list(request):
    courses = Course.objects.filter(status='published').annotate(
        avg_rating=Avg('reviews__rating'),
        enrollment_count=Count('enrollments')
    )
    query = request.GET.get('q', '')
    category = request.GET.get('category', '')
    level = request.GET.get('level', '')

    if query:
        courses = courses.filter(Q(title__icontains=query) | Q(description__icontains=query))
    if category:
        courses = courses.filter(category__slug=category)
    if level:
        courses = courses.filter(level=level)

    context = {
        'courses': courses,
        'query': query,
        'levels': Course.LEVEL_CHOICES,
    }
    return render(request, 'courses/course_list.html', context)


def course_detail(request, slug):
    course = get_object_or_404(Course, slug=slug, status='published')
    lessons = course.lessons.all()
    reviews = course.reviews.filter(is_approved=True)
    is_enrolled = False
    progress = 0
    user_has_reviewed = False
    can_take_final_quiz = False

    if request.user.is_authenticated:
        is_enrolled = course.is_enrolled(request.user)
        if is_enrolled:
            progress = calculate_progress(request.user, course)
            # Allow final quiz only if all lessons are completed
            can_take_final_quiz = (progress == 100)
        user_has_reviewed = Review.objects.filter(course=course, student=request.user).exists()

    return render(request, 'courses/course_detail.html', {
        'course': course,
        'lessons': lessons,
        'reviews': reviews,
        'is_enrolled': is_enrolled,
        'progress': progress,
        'user_has_reviewed': user_has_reviewed,
        'can_take_final_quiz': can_take_final_quiz,
    })


@login_required
def create_course(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if profile.role != 'instructor':
        messages.error(request, 'Only instructors can create courses.')
        return redirect('accounts:dashboard')
    if request.method == 'POST':
        form = CourseForm(request.POST, request.FILES)
        if form.is_valid():
            course = form.save(commit=False)
            course.instructor = request.user
            course.save()
            messages.success(request, 'Course created successfully!')
            return redirect('courses:course_detail', slug=course.slug)
    else:
        form = CourseForm()
    return render(request, 'courses/create_course.html', {'form': form})


@login_required
def edit_course(request, slug):
    course = get_object_or_404(Course, slug=slug)
    if course.instructor != request.user:
        messages.error(request, 'You can only edit your own courses.')
        return redirect('accounts:dashboard')
    if request.method == 'POST':
        form = CourseForm(request.POST, request.FILES, instance=course)
        if form.is_valid():
            form.save()
            messages.success(request, 'Course updated successfully!')
            return redirect('courses:course_detail', slug=course.slug)
    else:
        form = CourseForm(instance=course)
    return render(request, 'courses/edit_course.html', {'form': form, 'course': course})


@login_required
def delete_course(request, slug):
    course = get_object_or_404(Course, slug=slug)
    if course.instructor != request.user:
        messages.error(request, 'You can only delete your own courses.')
        return redirect('accounts:dashboard')
    if request.method == 'POST':
        course.delete()
        messages.success(request, 'Course deleted successfully!')
    return redirect('accounts:dashboard')


@login_required
def add_lesson(request, slug):
    course = get_object_or_404(Course, slug=slug)
    if course.instructor != request.user:
        messages.error(request, 'You can only add lessons to your own courses.')
        return redirect('accounts:dashboard')
    if request.method == 'POST':
        form = LessonForm(request.POST, request.FILES)
        if form.is_valid():
            lesson = form.save(commit=False)
            lesson.course = course
            lesson.save()
            messages.success(request, 'Lesson added successfully!')
            return redirect('courses:course_detail', slug=course.slug)
    else:
        form = LessonForm()
    return render(request, 'courses/add_lesson.html', {'form': form, 'course': course})


@login_required
def enroll_course(request, slug):
    course = get_object_or_404(Course, slug=slug, status='published')
    
    # Check if course is paid
    if course.price > 0:
        messages.error(request, 'This is a paid course. Please use the "Buy Now" button.')
        return redirect('courses:course_detail', slug=slug)
        
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if profile.role == 'instructor':
        messages.error(request, 'Instructors cannot enroll in courses.')
        return redirect('courses:course_detail', slug=slug)
    enrollment, created = Enrollment.objects.get_or_create(
        student=request.user, course=course, defaults={'is_active': True}
    )
    if created:
        messages.success(request, f'You are now enrolled in {course.title} for free!')
    else:
        messages.info(request, 'You are already enrolled in this course.')
    first_lesson = course.lessons.first()
    if first_lesson:
        return redirect('courses:lesson_detail', slug=slug, lesson_order=first_lesson.order)
    return redirect('courses:course_detail', slug=slug)


@login_required
def my_learning(request):
    enrollments = request.user.enrollments.filter(is_active=True).select_related('course')
    learning_data = []
    for enrollment in enrollments:
        course = enrollment.course
        progress = calculate_progress(request.user, course)
        learning_data.append({
            'enrollment': enrollment,
            'course': course,
            'progress': progress,
        })
    return render(request, 'courses/my_learning.html', {'learning_data': learning_data})


@login_required
def lesson_detail(request, slug, lesson_order):
    course = get_object_or_404(Course, slug=slug, status='published')
    lesson = get_object_or_404(Lesson, course=course, order=lesson_order)
    is_enrolled = course.is_enrolled(request.user)
    is_completed = False
    progress = 0

    if is_enrolled:
        progress_obj, _ = Progress.objects.get_or_create(student=request.user, lesson=lesson)
        is_completed = progress_obj.completed
        progress = calculate_progress(request.user, course)

    next_lesson = Course.objects.get(slug=slug).lessons.filter(order__gt=lesson_order).order_by('order').first()
    prev_lesson = Course.objects.get(slug=slug).lessons.filter(order__lt=lesson_order).order_by('-order').first()

    resources = lesson.resources.all()
    assignments = lesson.assignments.all()
    
    # Check for existing submissions
    submissions = {}
    if request.user.is_authenticated:
        for assignment in assignments:
            submissions[assignment.id] = AssignmentSubmission.objects.filter(
                assignment=assignment, student=request.user
            ).first()

    assignment_form = AssignmentSubmissionForm()

    return render(request, 'courses/lesson_detail.html', {
        'course': course,
        'lesson': lesson,
        'is_enrolled': is_enrolled,
        'is_completed': is_completed,
        'progress': progress,
        'next_lesson': next_lesson,
        'prev_lesson': prev_lesson,
        'resources': resources,
        'assignments': assignments,
        'submissions': submissions,
        'assignment_form': assignment_form,
    })


@login_required
def submit_assignment(request, assignment_id):
    assignment = get_object_or_404(Assignment, id=assignment_id)
    course = assignment.lesson.course
    
    if not course.is_enrolled(request.user):
        messages.error(request, 'You must be enrolled to submit assignments.')
        return redirect('courses:course_detail', slug=course.slug)

    if request.method == 'POST':
        submission, created = AssignmentSubmission.objects.get_or_create(
            assignment=assignment, 
            student=request.user
        )
        form = AssignmentSubmissionForm(request.POST, request.FILES, instance=submission)
        if form.is_valid():
            sub = form.save(commit=False)
            sub.status = 'submitted'
            sub.submitted_at = timezone.now()
            sub.save()
            messages.success(request, 'Assignment submitted successfully!')
        else:
            messages.error(request, 'Error submitting assignment. Please check the file format.')
            
    return redirect('courses:lesson_detail', slug=course.slug, lesson_order=assignment.lesson.order)


@login_required
def mark_lesson_complete(request, slug, lesson_order):
    course = get_object_or_404(Course, slug=slug)
    lesson = get_object_or_404(Lesson, course=course, order=lesson_order)
    if not course.is_enrolled(request.user):
        messages.error(request, 'You must be enrolled to mark lessons complete.')
        return redirect('courses:course_detail', slug=slug)

    progress, created = Progress.objects.get_or_create(student=request.user, lesson=lesson)
    if not progress.completed:
        progress.completed = True
        progress.completed_at = timezone.now()
        progress.save()
        messages.success(request, 'Lesson marked as complete!')

    return redirect('courses:lesson_detail', slug=slug, lesson_order=lesson_order)


@login_required
def course_quizzes(request, slug):
    """Display all quizzes for a specific course"""
    course = get_object_or_404(Course, slug=slug, status='published')
    
    # Check if user is enrolled
    is_enrolled = course.is_enrolled(request.user)
    if not is_enrolled:
        messages.error(request, 'You must be enrolled to access quizzes.')
        return redirect('courses:course_detail', slug=slug)
    
    # Calculate progress
    progress = calculate_progress(request.user, course) if request.user.is_authenticated else 0
    can_take_quiz = (progress == 100)
    
    # Get all quizzes for this course with user's attempts
    quizzes = course.quizzes.all().prefetch_related('questions')
    
    quiz_data = []
    for quiz in quizzes:
        attempts = QuizAttempt.objects.filter(quiz=quiz, student=request.user).order_by('-submitted_at')
        best_attempt = attempts.first()
        
        quiz_data.append({
            'quiz': quiz,
            'attempts': attempts.count(),
            'best_score': best_attempt.score if best_attempt else None,
            'best_passed': best_attempt.passed if best_attempt else None,
            'last_attempt': best_attempt.submitted_at if best_attempt else None,
        })
    
    context = {
        'course': course,
        'quiz_data': quiz_data,
        'is_enrolled': is_enrolled,
        'progress': progress,
        'can_take_quiz': can_take_quiz,
    }
    return render(request, 'courses/course_quizzes.html', context)


@login_required
def take_quiz(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id)
    course = quiz.course
    
    # Check if user is enrolled
    if not course.is_enrolled(request.user):
        messages.error(request, 'You must be enrolled to take this quiz.')
        return redirect('courses:course_detail', slug=course.slug)
    
    # Check if user has completed all lessons
    progress = calculate_progress(request.user, course)
    if progress < 100:
        messages.error(request, 'You must complete all lessons before taking the final quiz.')
        return redirect('courses:course_detail', slug=course.slug)
    
    # Get questions and ensure they exist
    questions = quiz.questions.all().prefetch_related('choices').order_by('order')
    if not questions.exists():
        messages.warning(request, 'This quiz has no questions yet.')
        return redirect('courses:course_detail', slug=course.slug)
    
    return render(request, 'courses/quiz.html', {'quiz': quiz, 'questions': questions})


@login_required
def submit_quiz(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id)
    course = quiz.course
    
    # Check if user is enrolled
    if not course.is_enrolled(request.user):
        messages.error(request, 'You must be enrolled to submit this quiz.')
        return redirect('courses:course_detail', slug=course.slug)
    
    # Check if user has completed all lessons
    progress = calculate_progress(request.user, course)
    if progress < 100:
        messages.error(request, 'You must complete all lessons before taking the final quiz.')
        return redirect('courses:course_detail', slug=course.slug)
    
    if request.method == 'POST':
        try:
            score = calculate_quiz_score(quiz, request.POST)
            passed = check_quiz_pass(score, quiz)
            attempt = QuizAttempt.objects.create(
                quiz=quiz,
                student=request.user,
                score=score,
                passed=passed,
            )
            messages.success(request, f'Quiz submitted! Score: {score}%')
            if passed:
                messages.success(request, 'Congratulations! You passed the quiz.')
            else:
                messages.warning(request, f'Not passed. Required: {quiz.passing_score}%')
            return render(request, 'courses/quiz_result.html', {
                'quiz': quiz,
                'attempt': attempt,
            })
        except Exception as e:
            messages.error(request, f'Error submitting quiz: {str(e)}')
            return redirect('courses:take_quiz', quiz_id=quiz_id)
    return redirect('courses:take_quiz', quiz_id=quiz_id)


@login_required
def quiz_history(request):
    """Display all quiz attempts for the current user"""
    attempts = QuizAttempt.objects.filter(student=request.user).select_related(
        'quiz', 'quiz__course'
    ).order_by('-submitted_at')
    
    # Get statistics
    total_attempts = attempts.count()
    passed_attempts = attempts.filter(passed=True).count()
    avg_score = attempts.aggregate(Avg('score'))['score__avg']
    
    context = {
        'attempts': attempts,
        'total_attempts': total_attempts,
        'passed_attempts': passed_attempts,
        'avg_score': round(avg_score) if avg_score else 0,
    }
    return render(request, 'courses/quiz_history.html', context)


@login_required
def certificate_view(request, slug):
    course = get_object_or_404(Course, slug=slug)
    certificate = Certificate.objects.filter(student=request.user, course=course).first()

    if not certificate:
        if check_certificate_eligibility(request.user, course):
            certificate = generate_certificate(request.user, course)
            messages.success(request, 'Certificate generated!')
        else:
            messages.warning(request, 'Complete all lessons and pass the quiz to get a certificate.')
            return redirect('courses:my_learning')

    return render(request, 'courses/certificate.html', {
        'certificate': certificate,
        'course': course,
    })


@login_required
def add_review(request, slug):
    course = get_object_or_404(Course, slug=slug)
    if not course.is_enrolled(request.user):
        messages.error(request, 'You must be enrolled to review a course.')
        return redirect('courses:course_detail', slug=slug)

    existing_review = Review.objects.filter(course=course, student=request.user).first()
    if existing_review:
        messages.info(request, 'You have already reviewed this course. Edit or delete your existing review.')
        return redirect('courses:edit_review', review_id=existing_review.id)

    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.course = course
            review.student = request.user
            review.save()
            messages.success(request, 'Thank you! Your review has been submitted and will appear after approval.')
            return redirect('courses:course_detail', slug=slug)
    else:
        form = ReviewForm()
    return render(request, 'courses/review.html', {'form': form, 'course': course})


@login_required
def edit_review(request, review_id):
    review = get_object_or_404(Review, id=review_id, student=request.user)
    if request.method == 'POST':
        form = ReviewForm(request.POST, instance=review)
        if form.is_valid():
            form.save()
            messages.success(request, 'Review updated!')
            return redirect('courses:course_detail', slug=review.course.slug)
    else:
        form = ReviewForm(instance=review)
    return render(request, 'courses/review.html', {'form': form, 'course': review.course})


@login_required
def delete_review(request, review_id):
    review = get_object_or_404(Review, id=review_id, student=request.user)
    course_slug = review.course.slug
    review.delete()
    messages.success(request, 'Review deleted.')
    return redirect('courses:course_detail', slug=course_slug)


@login_required
def instructor_dashboard(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if profile.role != 'instructor':
        messages.error(request, 'Only instructors can access the instructor dashboard.')
        return redirect('accounts:dashboard')

    courses = Course.objects.filter(instructor=request.user).annotate(
        student_count=Count('enrollments', distinct=True),
        avg_rating=Avg('reviews__rating')
    ).order_by('-created_at')

    total_students = Enrollment.objects.filter(course__instructor=request.user).values('student').distinct().count()
    
    # Revenue calculation from payments
    total_revenue = Payment.objects.filter(
        course__instructor=request.user, 
        status='completed'
    ).aggregate(total=Sum('amount'))['total'] or 0

    active_courses_count = courses.filter(status='published').count()
    
    recent_reviews = Review.objects.filter(
        course__instructor=request.user
    ).select_related('course', 'student').order_by('-created_at')[:5]

    recent_enrollments = Enrollment.objects.filter(
        course__instructor=request.user
    ).select_related('course', 'student').order_by('-enrolled_at')[:5]

    context = {
        'courses': courses,
        'total_students': total_students,
        'total_revenue': total_revenue,
        'active_courses_count': active_courses_count,
        'recent_reviews': recent_reviews,
        'recent_enrollments': recent_enrollments,
        'avg_rating': courses.aggregate(Avg('avg_rating'))['avg_rating__avg'] or 0,
        'live_sessions': LiveSession.objects.filter(instructor=request.user).select_related('course')[:5],
    }
    return render(request, 'courses/instructor_dashboard.html', context)


# Live Session Views

@login_required
def create_live_session(request, slug):
    """Create a new live session for a course"""
    course = get_object_or_404(Course, slug=slug)
    if course.instructor != request.user:
        messages.error(request, 'Only the course instructor can create live sessions.')
        return redirect('accounts:dashboard')
    
    if request.method == 'POST':
        form = LiveSessionForm(request.POST)
        if form.is_valid():
            session = form.save(commit=False)
            session.course = course
            session.instructor = request.user
            session.save()
            messages.success(request, 'Live session created successfully!')
            return redirect('courses:course_detail', slug=course.slug)
    else:
        form = LiveSessionForm()
    
    return render(request, 'courses/create_live_session.html', {
        'form': form,
        'course': course,
    })


@login_required
def edit_live_session(request, slug, session_id):
    """Edit an existing live session"""
    course = get_object_or_404(Course, slug=slug)
    session = get_object_or_404(LiveSession, id=session_id, course=course)
    
    if course.instructor != request.user:
        messages.error(request, 'Only the course instructor can edit live sessions.')
        return redirect('accounts:dashboard')
    
    if request.method == 'POST':
        form = LiveSessionForm(request.POST, instance=session)
        if form.is_valid():
            form.save()
            messages.success(request, 'Live session updated successfully!')
            return redirect('courses:course_detail', slug=course.slug)
    else:
        form = LiveSessionForm(instance=session)
    
    return render(request, 'courses/edit_live_session.html', {
        'form': form,
        'course': course,
        'session': session,
    })


@login_required
def delete_live_session(request, slug, session_id):
    """Delete a live session"""
    course = get_object_or_404(Course, slug=slug)
    session = get_object_or_404(LiveSession, id=session_id, course=course)
    
    if course.instructor != request.user:
        messages.error(request, 'Only the course instructor can delete live sessions.')
        return redirect('accounts:dashboard')
    
    if request.method == 'POST':
        session.delete()
        messages.success(request, 'Live session deleted successfully!')
    
    return redirect('courses:course_detail', slug=course.slug)


@login_required
def live_session_detail(request, slug, session_id):
    """View live session details"""
    course = get_object_or_404(Course, slug=slug, status='published')
    session = get_object_or_404(LiveSession, id=session_id, course=course)
    
    is_enrolled = course.is_enrolled(request.user)
    is_registered = False
    
    if request.user.is_authenticated and is_enrolled:
        is_registered = LiveSessionRegistration.objects.filter(
            session=session, student=request.user
        ).exists()
    
    is_instructor = course.instructor == request.user
    
    return render(request, 'courses/live_session_detail.html', {
        'course': course,
        'session': session,
        'is_enrolled': is_enrolled,
        'is_registered': is_registered,
        'is_instructor': is_instructor,
    })


@login_required
def register_live_session(request, slug, session_id):
    """Register for a live session"""
    course = get_object_or_404(Course, slug=slug, status='published')
    session = get_object_or_404(LiveSession, id=session_id, course=course)
    
    if not course.is_enrolled(request.user):
        messages.error(request, 'You must be enrolled to register for live sessions.')
        return redirect('courses:course_detail', slug=slug)
    
    registration, created = LiveSessionRegistration.objects.get_or_create(
        session=session, student=request.user
    )
    
    if created:
        messages.success(request, f'Registered for {session.title}!')
    else:
        messages.info(request, 'You are already registered for this session.')
    
    return redirect('courses:live_session_detail', slug=slug, session_id=session_id)


@login_required
def unregister_live_session(request, slug, session_id):
    """Unregister from a live session"""
    course = get_object_or_404(Course, slug=slug)
    session = get_object_or_404(LiveSession, id=session_id, course=course)
    
    registration = LiveSessionRegistration.objects.filter(
        session=session, student=request.user
    ).first()
    
    if registration:
        registration.delete()
        messages.success(request, 'Unregistered from the session.')
    
    return redirect('courses:live_session_detail', slug=slug, session_id=session_id)


@login_required
def my_live_sessions(request):
    """View all live sessions the user is registered for"""
    registrations = LiveSessionRegistration.objects.filter(
        student=request.user
    ).select_related('session', 'session__course')
    
    upcoming_sessions = []
    past_sessions = []
    
    now = timezone.now()
    for reg in registrations:
        session_data = {
            'registration': reg,
            'session': reg.session,
            'course': reg.session.course,
        }
        if reg.session.next_occurrence() > now:
            upcoming_sessions.append(session_data)
        else:
            past_sessions.append(session_data)
    
    return render(request, 'courses/my_live_sessions.html', {
        'upcoming_sessions': upcoming_sessions,
        'past_sessions': past_sessions,
    })


@login_required
def create_live_session_quick(request):
    """Quick create live session from instructor dashboard modal"""
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if profile.role != 'instructor':
        messages.error(request, 'Only instructors can create live sessions.')
        return redirect('accounts:dashboard')
    
    if request.method == 'POST':
        course_slug = request.POST.get('course_slug')
        title = request.POST.get('title')
        scheduled_at = request.POST.get('scheduled_at')
        duration_minutes = request.POST.get('duration_minutes', 60)
        meeting_link = request.POST.get('meeting_link', '')
        max_participants = request.POST.get('max_participants', 100)
        is_recurring = request.POST.get('is_recurring') == 'true'
        frequency = request.POST.get('frequency')
        daily_time = request.POST.get('daily_time')
        timezone_val = request.POST.get('timezone', 'Asia/Kolkata')
        
        try:
            course = Course.objects.get(slug=course_slug, instructor=request.user)
            from datetime import datetime
            scheduled_at_dt = datetime.strptime(scheduled_at, '%Y-%m-%dT%H:%M')
            
            LiveSession.objects.create(
                course=course,
                instructor=request.user,
                title=title,
                scheduled_at=scheduled_at_dt,
                duration_minutes=int(duration_minutes),
                meeting_link=meeting_link,
                max_participants=int(max_participants),
                status='scheduled',
                is_recurring=is_recurring,
                frequency=frequency if is_recurring else None,
                daily_time=daily_time if (is_recurring and daily_time) else None,
                timezone=timezone_val
            )
            messages.success(request, f'Live session "{title}" created successfully!')
        except Course.DoesNotExist:
            messages.error(request, 'Course not found or you are not the instructor.')
        except Exception as e:
            messages.error(request, f'Error creating session: {str(e)}')
    
    return redirect('courses:instructor_dashboard')
