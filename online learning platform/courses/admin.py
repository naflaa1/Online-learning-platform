from django.contrib import admin
from .models import (
    Category, Course, Lesson, Enrollment, Progress, Quiz, Question, Choice, 
    QuizAttempt, Review, Certificate, Resource, Assignment, AssignmentSubmission,
    LiveSession, LiveSessionRegistration
)


class LessonInline(admin.TabularInline):
    model = Lesson
    extra = 1


class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 1


class QuestionInline(admin.TabularInline):
    model = Question
    extra = 1
    inlines = [ChoiceInline]


class ResourceInline(admin.TabularInline):
    model = Resource
    extra = 1


class AssignmentInline(admin.StackedInline):
    model = Assignment
    extra = 1


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'created_at']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['title', 'instructor', 'category', 'status', 'level', 'created_at']
    list_filter = ['status', 'level', 'category', 'created_at']
    search_fields = ['title', 'description']
    prepopulated_fields = {'slug': ('title',)}
    inlines = [LessonInline]


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ['title', 'course', 'lesson_type', 'order', 'created_at']
    list_filter = ['lesson_type', 'course']
    inlines = [ResourceInline, AssignmentInline]


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ['student', 'course', 'enrolled_at', 'is_active']
    list_filter = ['is_active', 'enrolled_at']
    search_fields = ['student__username', 'course__title']


@admin.register(Progress)
class ProgressAdmin(admin.ModelAdmin):
    list_display = ['student', 'lesson', 'completed', 'completed_at']
    list_filter = ['completed']
    search_fields = ['student__username', 'lesson__title']


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ['title', 'course', 'passing_score', 'created_at']
    list_filter = ['course']
    search_fields = ['title']


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ['text', 'quiz', 'order']
    list_filter = ['quiz']


@admin.register(Choice)
class ChoiceAdmin(admin.ModelAdmin):
    list_display = ['text', 'question', 'is_correct']
    list_filter = ['is_correct']


@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ['student', 'quiz', 'score', 'passed', 'submitted_at']
    list_filter = ['passed', 'submitted_at']
    search_fields = ['student__username', 'quiz__title']


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['course', 'student', 'rating', 'is_approved', 'created_at']
    list_filter = ['rating', 'is_approved']
    search_fields = ['course__title', 'student__username']


@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ['student', 'course', 'certificate_id', 'issued_at']
    search_fields = ['student__username', 'course__title', 'certificate_id']


@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    list_display = ['title', 'lesson', 'resource_type', 'created_at']
    list_filter = ['resource_type', 'lesson__course']
    search_fields = ['title', 'lesson__title']


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ['title', 'lesson', 'due_date', 'points']
    list_filter = ['lesson__course', 'due_date']
    search_fields = ['title', 'lesson__title']


@admin.register(AssignmentSubmission)
class AssignmentSubmissionAdmin(admin.ModelAdmin):
    list_display = ['student', 'assignment', 'status', 'submitted_at', 'grade']
    list_filter = ['status', 'assignment__lesson__course']
    search_fields = ['student__username', 'assignment__title']


@admin.register(LiveSession)
class LiveSessionAdmin(admin.ModelAdmin):
    list_display = ['title', 'course', 'instructor', 'scheduled_at', 'status', 'max_participants']
    list_filter = ['status', 'course', 'scheduled_at']
    search_fields = ['title', 'course__title']
    raw_id_fields = ['course', 'instructor']


@admin.register(LiveSessionRegistration)
class LiveSessionRegistrationAdmin(admin.ModelAdmin):
    list_display = ['session', 'student', 'registered_at', 'attended']
    list_filter = ['attended', 'session__course']
    search_fields = ['student__username', 'session__title']
