from django.db import models
from django.contrib.auth.models import User


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Categories'

    def __str__(self):
        return self.name


class Course(models.Model):
    STATUS_CHOICES = (
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('archived', 'Archived'),
    )
    LEVEL_CHOICES = (
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
    )

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    description = models.TextField()
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='courses')
    instructor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_courses')
    image = models.ImageField(upload_to='course_banners/', blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    level = models.CharField(max_length=20, choices=LEVEL_CHOICES, default='beginner')
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    duration_hours = models.PositiveIntegerField(default=0)
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def average_rating(self):
        reviews = self.reviews.filter(is_approved=True)
        if reviews.exists():
            return reviews.aggregate(models.Avg('rating'))['rating__avg']
        return 0.0

    def total_lessons(self):
        return self.lessons.count()

    def completed_lessons_count(self, student):
        from courses.models import Progress
        completed = 0
        for lesson in self.lessons.all():
            if Progress.objects.filter(student=student, lesson=lesson, completed=True).exists():
                completed += 1
        return completed

    def progress_percentage(self, student):
        total = self.total_lessons()
        if total == 0:
            return 0
        completed = self.completed_lessons_count(student)
        return int((completed / total) * 100)

    def is_enrolled(self, student):
        return self.enrollments.filter(student=student, is_active=True).exists()

    @property
    def thumbnail(self):
        # Course-specific overrides take precedence
        if 'advanced-product-management' in self.slug:
            return '/static/images/Advanced Product Management.jpg'

        if 'practical-accounting-basics' in self.slug:
            return '/media/course_banners/practical_accounting_basics_new.png'

        if 'practical-project-management' in self.slug:
            return '/media/course_banners/Practical_Project_Management.jfif'

        if 'zero-to-hero-digital-marketing' in self.slug:
            return '/media/course_banners/digital_marketing_zero_to_hero_new.png'

        if 'zero-to-hero-seo' in self.slug:
            return '/media/course_banners/seo.jfif'

        if 'zero-to-hero-content-strategy' in self.slug:
            return '/media/course_banners/Zero_to_HeroContent_Strategy.jfif'

        if 'advanced-smart-contracts' in self.slug:
            return '/media/course_banners/Advanced_Smart_Contracts.jfif'

        if 'hands-on-svelte' in self.slug:
            return '/media/course_banners/Hands-On_Svelte.png'

        if 'applied-angular' in self.slug:
            return '/static/images/Applied Angular.jfif'

        if 'zero-to-hero-machine-learning' in self.slug:
            return '/static/images/Zero to HeroMachine Learning.png'

        # if course thumbnails are stored in media/course_banners (ImageField), ensure MEDIA paths work
        if self.image:
            return self.image.url

        # Smart category-based images

        mapping = {
            'programming': 'https://images.unsplash.com/photo-1587620962725-abab7fe55159?auto=format&fit=crop&q=80&w=800',
            'data-science': 'https://images.unsplash.com/photo-1551288049-bebda4e38f71?auto=format&fit=crop&q=80&w=800',
            'design': 'https://images.unsplash.com/photo-1581291518151-0107e7424118?auto=format&fit=crop&q=80&w=800',
            'business': 'https://images.unsplash.com/photo-1507679799987-c73779587ccf?auto=format&fit=crop&q=80&w=800',
            'marketing': 'https://images.unsplash.com/photo-1557838923-2985c318be48?auto=format&fit=crop&q=80&w=800',
            'photography': 'https://images.unsplash.com/photo-1452587925148-ce544e77e70d?auto=format&fit=crop&q=80&w=800',
            'video-editing': 'https://images.unsplash.com/photo-1574717024653-61fd2cf4d44d?auto=format&fit=crop&q=80&w=800',
            'music': 'https://images.unsplash.com/photo-1511379938547-c1f69419868d?auto=format&fit=crop&q=80&w=800',
            'leadership': 'https://images.unsplash.com/photo-1517245386807-bb43f82c33c4?auto=format&fit=crop&q=80&w=800',
        }
        
        # Fallback to category slug or default
        return mapping.get(self.category.slug, 'https://images.unsplash.com/photo-1501504905252-473c47e087f8?auto=format&fit=crop&q=80&w=800')

    def __str__(self):
        return self.title


class Module(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='modules')
    title = models.CharField(max_length=200)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['course', 'order']

    def __str__(self):
        return f"{self.course.title} - Module {self.order}: {self.title}"


class Lesson(models.Model):
    LESSON_TYPE_CHOICES = (
        ('video', 'Video'),
        ('text', 'Text'),
        ('image', 'Image'),
    )

    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='lessons')
    module = models.ForeignKey(Module, on_delete=models.SET_NULL, null=True, blank=True, related_name='lessons')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    lesson_type = models.CharField(max_length=10, choices=LESSON_TYPE_CHOICES, default='text')
    content = models.TextField()
    video_url = models.URLField(blank=True, null=True, help_text='YouTube/Vimeo embed URL')
    image = models.ImageField(upload_to='lesson_images/', blank=True, null=True)
    order = models.PositiveIntegerField(default=0)
    duration_minutes = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['course', 'order']
        unique_together = ['course', 'order']

    def __str__(self):
        return f"Lesson {self.order}: {self.title}"


class Enrollment(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='enrollments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    enrolled_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ['student', 'course']

    def __str__(self):
        return f"{self.student.username} -> {self.course.title}"


class Progress(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='progress_records')
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE)
    completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['student', 'lesson']

    def __str__(self):
        status = 'Done' if self.completed else 'Pending'
        return f"{self.student.username} - {self.lesson.title} ({status})"


class Quiz(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='quizzes')
    lesson = models.ForeignKey(Lesson, on_delete=models.SET_NULL, null=True, blank=True, related_name='quizzes')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    passing_score = models.PositiveIntegerField(default=70, help_text='Min % to pass')
    created_at = models.DateTimeField(auto_now_add=True)

    def total_questions(self):
        return self.questions.count()

    def __str__(self):
        return self.title


class Question(models.Model):
    QUESTION_TYPE_CHOICES = (
        ('mcq', 'Multiple Choice'),
        ('tf', 'True/False'),
        ('fib', 'Fill in the Blanks'),
        ('sa', 'Short Answer'),
    )
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='questions')
    text = models.TextField()
    question_type = models.CharField(max_length=10, choices=QUESTION_TYPE_CHOICES, default='mcq')
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['quiz', 'order']

    def __str__(self):
        return self.text[:80]


class Choice(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='choices')
    text = models.CharField(max_length=300)
    is_correct = models.BooleanField(default=False)

    def __str__(self):
        status = 'Correct' if self.is_correct else 'Wrong'
        return f"{self.text[:50]} ({status})"


class QuizAttempt(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='attempts')
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='quiz_attempts')
    score = models.PositiveIntegerField(default=0)
    passed = models.BooleanField(default=False)
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        status = 'Passed' if self.passed else 'Failed'
        return f"{self.student.username} - {self.quiz.title} - {self.score}% ({status})"


class Review(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='reviews')
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')
    rating = models.PositiveIntegerField(help_text='Rating 1-5')
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_approved = models.BooleanField(default=True)

    class Meta:
        unique_together = ['course', 'student']

    def __str__(self):
        return f"Review: {self.course.title} by {self.student.username} ({self.rating}/5)"


class Resource(models.Model):
    RESOURCE_TYPE_CHOICES = (
        ('pdf', 'PDF Note'),
        ('slides', 'Slides'),
        ('link', 'External Link'),
        ('other', 'Other'),
    )

    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='resources')
    title = models.CharField(max_length=200)
    file = models.FileField(upload_to='lesson_resources/', blank=True, null=True)
    external_url = models.URLField(blank=True, null=True)
    resource_type = models.CharField(max_length=10, choices=RESOURCE_TYPE_CHOICES, default='pdf')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} ({self.get_resource_type_display()})"


class Assignment(models.Model):
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='assignments')
    title = models.CharField(max_length=200)
    description = models.TextField()
    file = models.FileField(upload_to='assignments/', blank=True, null=True)
    due_date = models.DateTimeField(blank=True, null=True)
    points = models.PositiveIntegerField(default=100)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class AssignmentSubmission(models.Model):
    STATUS_CHOICES = (
        ('submitted', 'Submitted'),
        ('graded', 'Graded'),
        ('re-submit', 'Requires Re-submission'),
    )

    assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE, related_name='submissions')
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='assignment_submissions')
    file = models.FileField(upload_to='submissions/')
    comment = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='submitted')
    submitted_at = models.DateTimeField(auto_now_add=True)
    grade = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    feedback = models.TextField(blank=True)

    class Meta:
        unique_together = ['assignment', 'student']

    def __str__(self):
        return f"{self.student.username} - {self.assignment.title}"


class LiveSession(models.Model):
    STATUS_CHOICES = (
        ('scheduled', 'Scheduled'),
        ('live', 'Live'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    )

    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='live_sessions')
    instructor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='hosted_sessions')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    scheduled_at = models.DateTimeField()
    duration_minutes = models.PositiveIntegerField(default=60)
    meeting_link = models.URLField(blank=True, null=True, help_text='Zoom/Google Meet link')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='scheduled')
    max_participants = models.PositiveIntegerField(default=100, help_text='Maximum number of participants')
    is_recurring = models.BooleanField(default=False)
    frequency = models.CharField(
        max_length=20,
        choices=[('daily', 'Daily'), ('weekly', 'Weekly')],
        blank=True,
        null=True
    )
    daily_time = models.TimeField(blank=True, null=True)
    timezone = models.CharField(
        max_length=50,
        default='Asia/Kolkata',
        choices=[
            ('Asia/Kolkata', 'IST'),
            ('UTC', 'UTC'),
            ('America/New_York', 'EST'),
        ]
    )
    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    @property
    def next_occurrence(self):
        """Return the next upcoming datetime for this session.

        Requirement implemented:
        - Always timezone-safe.
        - If session time is already past, move it forward weekly until it is future.
        - For non-recurring sessions, returns scheduled_at unchanged.
        """
        if not self.is_recurring:
            return self.scheduled_at

        now = timezone.now()

        # Start from the originally scheduled datetime.
        next_date = self.scheduled_at

        # Weekly recurring: keep adding 7 days until in the future.
        # (If you later support 'daily', you can extend this similarly.)
        while next_date < now:
            next_date += timedelta(days=7)

        return next_date

    def __str__(self):
        return f"{self.title} - {self.course.title}"


class LiveSessionRegistration(models.Model):
    session = models.ForeignKey(LiveSession, on_delete=models.CASCADE, related_name='registrations')
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='live_session_registrations')
    registered_at = models.DateTimeField(auto_now_add=True)
    attended = models.BooleanField(default=False)

    class Meta:
        unique_together = ['session', 'student']

    def __str__(self):
        return f"{self.student.username} - {self.session.title}"


class Certificate(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='certificates')
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    issued_at = models.DateTimeField(auto_now_add=True)
    certificate_id = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return f"Cert: {self.student.username} - {self.course.title}"
