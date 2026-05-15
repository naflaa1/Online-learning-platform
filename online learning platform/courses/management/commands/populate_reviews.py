from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from courses.models import Course, Review, Enrollment
import random


class Command(BaseCommand):
    help = 'Populate reviews for all courses'

    def handle(self, *args, **options):
        # Sample reviews data
        reviews_data = [
            {
                'rating': 5,
                'comment': 'Excellent course! The instructor explains concepts very clearly and the course material is well-organized. I would definitely recommend this to anyone wanting to learn.'
            },
            {
                'rating': 5,
                'comment': 'Outstanding content and great teaching style. The course covers everything I needed to know and more. Highly recommended!'
            },
            {
                'rating': 4,
                'comment': 'Very good course with comprehensive material. Could have more practical examples, but overall very satisfied with the quality.'
            },
            {
                'rating': 4,
                'comment': 'Great course! The instructor is knowledgeable and engaging. Would be perfect with more hands-on projects.'
            },
            {
                'rating': 5,
                'comment': 'Amazing! This course exceeded my expectations. The lessons are clear, the assignments are practical, and I learned so much.'
            },
            {
                'rating': 3,
                'comment': 'Good course, but some topics could be explained better. The pace is a bit fast in some sections.'
            },
            {
                'rating': 4,
                'comment': 'Solid course with good content. I appreciated the resources provided. Some topics could use more depth.'
            },
            {
                'rating': 5,
                'comment': 'Perfect for beginners! The instructor breaks down complex concepts into easy-to-understand lessons.'
            },
            {
                'rating': 4,
                'comment': 'Really enjoyed this course. Well-structured and engaging. Recommend to all students.'
            },
            {
                'rating': 5,
                'comment': 'This is exactly what I was looking for. Comprehensive, well-taught, and incredibly valuable. Well done!'
            },
        ]

        # Get all courses and users
        courses = Course.objects.all()
        users = User.objects.all()

        if not users.exists():
            self.stdout.write(self.style.ERROR('No users found in the system'))
            return

        if not courses.exists():
            self.stdout.write(self.style.ERROR('No courses found in the system'))
            return

        review_count = 0
        skipped = 0

        for course in courses:
            # Get random users (3-5 reviews per course)
            num_reviews = random.randint(3, min(5, len(users)))
            selected_users = random.sample(list(users), num_reviews)

            for user in selected_users:
                # Check if review already exists
                if Review.objects.filter(course=course, student=user).exists():
                    skipped += 1
                    continue

                # Ensure user is enrolled
                Enrollment.objects.get_or_create(
                    student=user,
                    course=course,
                    defaults={'is_active': True}
                )

                # Create review
                review_data = random.choice(reviews_data)
                Review.objects.create(
                    course=course,
                    student=user,
                    rating=review_data['rating'],
                    comment=review_data['comment'],
                    is_approved=True
                )
                review_count += 1
                self.stdout.write(
                    self.style.SUCCESS(
                        f'✓ Created review for {user.username} on {course.title}'
                    )
                )

        self.stdout.write(
            self.style.SUCCESS(
                f'\n✓ Population complete!\n'
                f'  Reviews created: {review_count}\n'
                f'  Skipped (existing): {skipped}'
            )
        )
