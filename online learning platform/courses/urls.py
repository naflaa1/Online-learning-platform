from django.urls import path
from . import views

app_name = 'courses'

urlpatterns = [
    path('instructor/dashboard/', views.instructor_dashboard, name='instructor_dashboard'),
    path('', views.course_list, name='course_list'),
    path('my-learning/', views.my_learning, name='my_learning'),
    path('my-live-sessions/', views.my_live_sessions, name='my_live_sessions'),
    path('quiz-history/', views.quiz_history, name='quiz_history'),
    path('create/', views.create_course, name='create_course'),
    path('quiz/<int:quiz_id>/', views.take_quiz, name='take_quiz'),
    path('quiz/<int:quiz_id>/submit/', views.submit_quiz, name='submit_quiz'),
    path('review/<int:review_id>/edit/', views.edit_review, name='edit_review'),
    path('review/<int:review_id>/delete/', views.delete_review, name='delete_review'),
    path('live-session/quick-create/', views.create_live_session_quick, name='create_live_session_quick'),
    path('<slug:slug>/', views.course_detail, name='course_detail'),
    path('<slug:slug>/quizzes/', views.course_quizzes, name='course_quizzes'),
    path('<slug:slug>/edit/', views.edit_course, name='edit_course'),
    path('<slug:slug>/delete/', views.delete_course, name='delete_course'),
    path('<slug:slug>/add-lesson/', views.add_lesson, name='add_lesson'),
    path('<slug:slug>/enroll/', views.enroll_course, name='enroll_course'),
    path('<slug:slug>/lesson/<int:lesson_order>/', views.lesson_detail, name='lesson_detail'),
    path('<slug:slug>/lesson/<int:lesson_order>/complete/', views.mark_lesson_complete, name='mark_lesson_complete'),
    path('<slug:slug>/review/', views.add_review, name='add_review'),
    path('<slug:slug>/certificate/', views.certificate_view, name='certificate'),
    path('assignment/<int:assignment_id>/submit/', views.submit_assignment, name='submit_assignment'),
    # Live Session URLs
    path('<slug:slug>/live-sessions/create/', views.create_live_session, name='create_live_session'),
    path('<slug:slug>/live-sessions/<int:session_id>/edit/', views.edit_live_session, name='edit_live_session'),
    path('<slug:slug>/live-sessions/<int:session_id>/delete/', views.delete_live_session, name='delete_live_session'),
    path('<slug:slug>/live-sessions/<int:session_id>/', views.live_session_detail, name='live_session_detail'),
    path('<slug:slug>/live-sessions/<int:session_id>/register/', views.register_live_session, name='register_live_session'),
    path('<slug:slug>/live-sessions/<int:session_id>/unregister/', views.unregister_live_session, name='unregister_live_session'),
]
