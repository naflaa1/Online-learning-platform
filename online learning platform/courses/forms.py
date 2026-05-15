from django import forms
from .models import Course, Lesson, Quiz, Review, AssignmentSubmission, LiveSession


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ['title', 'slug', 'description', 'category', 'image', 'status', 'level', 'price', 'duration_hours']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Course title'}),
            'description': forms.Textarea(attrs={'rows': 5, 'placeholder': 'Describe your course...'}),
        }


class LessonForm(forms.ModelForm):
    class Meta:
        model = Lesson
        fields = ['title', 'description', 'lesson_type', 'content', 'video_url', 'image', 'order', 'duration_minutes']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Lesson title'}),
            'description': forms.Textarea(attrs={'rows': 3}),
            'content': forms.Textarea(attrs={'rows': 8, 'placeholder': 'Lesson content...'}),
            'video_url': forms.URLInput(attrs={'placeholder': 'https://...'}),
        }


class QuizForm(forms.ModelForm):
    class Meta:
        model = Quiz
        fields = ['title', 'description', 'passing_score']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Quiz title'}),
            'description': forms.Textarea(attrs={'rows': 3}),
        }


class ReviewForm(forms.ModelForm):
    rating = forms.ChoiceField(
        choices=[(i, str(i)) for i in range(1, 6)],
        widget=forms.RadioSelect,
        label="Rating (1-5 stars)"
    )
    
    class Meta:
        model = Review
        fields = ['rating', 'comment']
        widgets = {
            'comment': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Write your review...',
                'class': 'form-control',
                'maxlength': '500',
                'name': 'comment'
            }),
        }


class AssignmentSubmissionForm(forms.ModelForm):
    class Meta:
        model = AssignmentSubmission
        fields = ['file', 'comment']
        widgets = {
            'comment': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Add a comment (optional)...'}),
        }


class LiveSessionForm(forms.ModelForm):
    class Meta:
        model = LiveSession
        fields = ['title', 'description', 'is_recurring', 'frequency', 'daily_time', 'timezone', 'duration_minutes', 'meeting_link', 'status', 'max_participants']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Session title'}),
            'description': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Describe what will be covered in this session...'}),
            'daily_time': forms.TimeInput(attrs={'type': 'time'}),
            'meeting_link': forms.URLInput(attrs={'placeholder': 'https://zoom.us/j... or https://meet.google.com/...'}),
        }
