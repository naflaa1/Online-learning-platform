#!/usr/bin/env python
"""
Script to populate live sessions for courses and instructors.
Usage: python manage.py shell < populate_live_sessions.py
"""
import os
import sys
import django
from datetime import datetime, timedelta
from django.utils import timezone

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from django.contrib.auth.models import User
from courses.models import Course, LiveSession
from accounts.models import Profile


def create_live_sessions():
    """Create sample live sessions for courses."""
    
    print("=" * 60)
    print("Creating Live Sessions")
    print("=" * 60)
    
    # Get published courses with instructors
    courses = Course.objects.filter(status='published').select_related('instructor')
    
    if not courses.exists():
        print("No published courses found!")
        return
    
    print(f"\nFound {courses.count()} published courses")
    
    # Sample live session data
    live_session_templates = [
        {
            'title': 'Live Q&A Session',
            'description': 'Join us for a live Q&A session where you can ask questions about the course material.',
            'duration_minutes': 60,
            'max_participants': 50,
        },
        {
            'title': 'Weekly Office Hours',
            'description': 'Weekly open office hours to discuss course concepts and get help with assignments.',
            'duration_minutes': 45,
            'max_participants': 30,
        },
        {
            'title': 'Hands-on Workshop',
            'description': 'Interactive workshop to practice what youve learned in the course.',
            'duration_minutes': 90,
            'max_participants': 25,
        },
        {
            'title': 'Guest Expert Talk',
            'description': 'Special guest speaker sharing industry insights and real-world experience.',
            'duration_minutes': 75,
            'max_participants': 100,
        },
        {
            'title': 'Final Project Review',
            'description': 'Review session for final projects and course completion tips.',
            'duration_minutes': 60,
            'max_participants': 40,
        },
    ]
    
    sessions_created = 0
    
    for course in courses:
        instructor = course.instructor
        print(f"\nProcessing: {course.title}")
        print(f"  Instructor: {instructor.username}")
        
        # Check if live sessions already exist for this course
        existing = LiveSession.objects.filter(course=course).count()
        if existing > 0:
            print(f"  Skipping - {existing} sessions already exist")
            continue
        
        # Create 2-3 live sessions per course
        num_sessions_to_create = min(3, len(live_session_templates))
        
            # Starting NEXT WEEK for proper testing (avoid immediate expiry)
        base_time = datetime.now() + timedelta(days=7)
        
        for i in range(num_sessions_to_create):
            template = live_session_templates[i]
            
            # Schedule sessions every 2 days starting next week
            scheduled_at = base_time + timedelta(days=i * 2)
            
            # Fixed times: 6PM, 7PM, 8PM next week onwards
            hours = [18, 19, 20]
            hour = hours[i % len(hours)]
            scheduled_at = scheduled_at.replace(hour=hour, minute=0, second=0, microsecond=0)
            
            # Alternate between scheduled and completed status
            if i == 0:
                status = 'scheduled'
            elif i == 1:
                status = 'scheduled'
            else:
                status = 'scheduled'
            
            session = LiveSession.objects.create(
                course=course,
                instructor=instructor,
                title=template['title'],
                description=template['description'],
                scheduled_at=timezone.make_aware(scheduled_at) if not timezone.is_aware(scheduled_at) else scheduled_at,
                duration_minutes=template['duration_minutes'],
                meeting_link=f"https://zoom.us/j/123456789{i+1}?pwd=TestPass123",  # Realistic Zoom-like
                status='scheduled',
                max_participants=template['max_participants'],
            )
            
            print(f"  Created: {session.title} ({scheduled_at.strftime('%Y-%m-%d %H:%M')})")
            sessions_created += 1
    
    print("\n" + "=" * 60)
    print(f"Summary: Created {sessions_created} live sessions")
    print("=" * 60)
    
    # Display summary
    print("\nAll Live Sessions:")
    print("-" * 60)
    for session in LiveSession.objects.all()[:20]:
        print(f"  {session.title}")
        print(f"    Course: {session.course.title}")
        print(f"    Instructor: {session.instructor.username}")
        print(f"    When: {session.scheduled_at.strftime('%Y-%m-%d %H:%M')}")
        print(f"    Status: {session.status}")
        print()


if __name__ == '__main__':
    create_live_sessions()
