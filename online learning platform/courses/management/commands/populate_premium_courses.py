import os
import sys
from datetime import datetime, timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone


class Command(BaseCommand):
    help = "Clone a fully-featured template course into specific target courses/instructors"

    def add_arguments(self, parser):
        parser.add_argument(
            "--template-slug",
            dest="template_slug",
            default="zero-to-hero-digital-marketing-alex_rivera",
            help="Slug of the template course to clone structure from",
        )
        parser.add_argument(
            "--targets",
            nargs="*",
            dest="targets",
            default=[],
            help="List of target course slugs to populate (space separated)",
        )
        parser.add_argument(
            "--start-days",
            dest="start_days",
            type=int,
            default=7,
            help="How many days from now to schedule live sessions (recurring not supported in clone)",
        )

    def handle(self, *args, **options):
        # Lazy imports to keep command import-safe
        from django.contrib.auth.models import User
        from courses.models import (
            Course,
            Lesson,
            Quiz,
            Question,
            Choice,
            Assignment,
            Resource,
            LiveSession,
        )

        template_slug = options["template_slug"]
        target_slugs = options["targets"]
        start_days = options["start_days"]

        # If no targets provided, infer from instructor expertise users created in DB
        if not target_slugs:
            target_users = ["elara_vane", "sophia_lee", "m_thorne"]
            target_slugs = list(
                Course.objects.filter(instructor__username__in=target_users).values_list("slug",)
            )
            # values_list("slug",) returns tuples; normalize.
            target_slugs = [t[0] for t in target_slugs]


        if not target_slugs:
            self.stdout.write(self.style.ERROR("No target course slugs found.") )
            return

        try:
            template_course = Course.objects.get(slug=template_slug)
        except Course.DoesNotExist:
            self.stdout.write(
                self.style.ERROR(f"Template course not found: {template_slug}")
            )
            return

        # Clone helper
        def clone_course_structure(src_course, dst_course):
            # Lessons
            lesson_map = {}  # src_lesson_id -> dst_lesson
            src_lessons = list(src_course.lessons.order_by("order"))

            # Clear existing content for idempotency
            dst_course.lessons.all().delete()

            for src_l in src_lessons:
                dst_l = Lesson.objects.create(
                    course=dst_course,
                    title=src_l.title,
                    description=src_l.description,
                    lesson_type=src_l.lesson_type,
                    content=src_l.content,
                    video_url=src_l.video_url,
                    image=src_l.image,
                    order=src_l.order,
                    duration_minutes=src_l.duration_minutes,
                )
                lesson_map[src_l.id] = dst_l

            # Quiz (course-level quiz; may reference lesson=None in your model)
            dst_course.quizzes.all().delete()
            for src_q in src_course.quizzes.all():
                dst_lesson = lesson_map.get(src_q.lesson_id) if src_q.lesson_id else None
                dst_q = Quiz.objects.create(
                    course=dst_course,
                    lesson=dst_lesson,
                    title=src_q.title,
                    description=src_q.description,
                    passing_score=src_q.passing_score,
                )

                # Questions + choices
                for src_qu in src_q.questions.all().order_by("order"):
                    dst_qu = Question.objects.create(
                        quiz=dst_q,
                        text=src_qu.text,
                        order=src_qu.order,
                    )
                    for src_ch in src_qu.choices.all().order_by("id"):
                        Choice.objects.create(
                            question=dst_qu,
                            text=src_ch.text,
                            is_correct=src_ch.is_correct,
                        )

            # Assignments and resources per lesson
            for src_l in src_lessons:
                dst_l = lesson_map[src_l.id]
                dst_l.assignments.all().delete()
                dst_l.resources.all().delete()

                for src_a in src_l.assignments.all().order_by("id"):
                    Assignment.objects.create(
                        lesson=dst_l,
                        title=src_a.title,
                        description=src_a.description,
                        file=src_a.file,
                        due_date=src_a.due_date,
                        points=src_a.points,
                    )

                for src_r in src_l.resources.all().order_by("id"):
                    Resource.objects.create(
                        lesson=dst_l,
                        title=src_r.title,
                        file=src_r.file,
                        external_url=src_r.external_url,
                        resource_type=src_r.resource_type,
                    )

            # Live sessions: clone from template (structure only)
            dst_course.live_sessions.all().delete()
            base_time = timezone.now() + timedelta(days=start_days)

            for idx, src_s in enumerate(src_course.live_sessions.order_by("id")):
                # Keep times spread out deterministically
                scheduled_at = (base_time + timedelta(days=idx * 2)).replace(
                    hour=src_s.scheduled_at.hour,
                    minute=src_s.scheduled_at.minute,
                    second=0,
                    microsecond=0,
                )

                LiveSession.objects.create(
                    course=dst_course,
                    instructor=dst_course.instructor,
                    title=src_s.title,
                    description=src_s.description,
                    scheduled_at=scheduled_at,
                    duration_minutes=src_s.duration_minutes,
                    meeting_link=src_s.meeting_link,
                    status=src_s.status,
                    max_participants=src_s.max_participants,
                    is_recurring=src_s.is_recurring,
                    frequency=src_s.frequency,
                    daily_time=src_s.daily_time,
                    timezone=src_s.timezone,
                )

        populated = 0
        for slug in target_slugs:
            try:
                dst_course = Course.objects.get(slug=slug)
            except Course.DoesNotExist:
                self.stdout.write(self.style.WARNING(f"Target course not found: {slug}"))
                continue

            clone_course_structure(template_course, dst_course)
            populated += 1
            self.stdout.write(self.style.SUCCESS(f"✓ Populated: {dst_course.title} ({dst_course.slug})"))

        self.stdout.write(self.style.SUCCESS(f"Done. Populated {populated} course(s)."))

