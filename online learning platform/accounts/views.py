from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import UserRegistrationForm, UserLoginForm, ProfileForm
from .models import Profile
from courses.models import Course
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404
from django.db.models import Avg


def home(request):
    featured_courses = Course.objects.filter(is_featured=True, status='published')[:6]
    expert_instructors = Profile.objects.filter(role='instructor', is_expert=True).select_related('user')[:4]
    
    return render(request, 'accounts/home.html', {
        'featured_courses': featured_courses,
        'expert_instructors': expert_instructors,
    })


def register_view(request):
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Account created for {username}! You can now log in.')
            return redirect('accounts:login')
    else:
        form = UserRegistrationForm()
    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')
    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {username}!')
                return redirect('accounts:dashboard')
            else:
                messages.error(request, 'Invalid username or password.')
    else:
        form = UserLoginForm()
    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('accounts:login')


@login_required
def dashboard_view(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if profile.role == 'student':
        enrollments = request.user.enrollments.filter(is_active=True)
        context = {
            'profile': profile,
            'enrollments': enrollments,
            'dashboard_type': 'student',
        }
        return render(request, 'accounts/dashboard.html', context)

    else:
        return redirect('courses:instructor_dashboard')


@login_required
def profile_view(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('accounts:dashboard')
    else:
        form = ProfileForm(instance=profile)
    return render(request, 'accounts/profile.html', {'form': form})


def instructor_detail_view(request, username):
    instructor = get_object_or_404(User, username=username)
    profile = get_object_or_404(Profile, user=instructor, role='instructor')
    
    courses = Course.objects.filter(instructor=instructor, status='published')
    
    # Instructor rating is computed from all approved course reviews for the instructor.
    # Note: template expects `instructor.avg_rating` / `avg_rating` and will display a fallback default.
    avg_rating = courses.aggregate(rating=Avg('reviews__rating'))['rating']

    return render(request, 'accounts/instructor_detail.html', {
        'instructor': instructor,
        'profile': profile,
        'courses': courses,
        'avg_rating': avg_rating,
    })

def instructor_list_view(request):
    instructors = Profile.objects.filter(role='instructor').select_related('user')
    return render(request, 'accounts/instructor_list.html', {'instructors': instructors})
