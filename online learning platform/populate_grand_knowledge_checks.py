import os
import django
import random

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from courses.models import Course, Lesson, Quiz, Question, Choice

def get_topics_for_course(course_title):
    # Mapping course themes to key topics
    themes = {
        "Advanced Smart Contracts": ["EVM", "Solidity", "Gas", "Security", "DeFi", "Storage", "Memory", "Yul", "Proxies", "Governance"],
        "Financial Modeling for Startups": ["SaaS", "Unit Economics", "Revenue", "Burn Rate", "Runway", "LTV", "CAC", "Churn", "Valuation", "Equity"],
        "Digital Banking Transformation": ["Open Banking", "PSD2", "APIs", "BaaS", "Challenger Banks", "Fintech", "Security", "User Experience", "Blockchain", "Legacy"],
        "Design Systems for Scale": ["Design Tokens", "Atomic Design", "Components", "Scalability", "Consistency", "Documentation", "Storybook", "Accessibility", "A11y", "Theme"],
        "Visual Storytelling & Brand Identity": ["Narrative", "Psychology", "Color", "Typography", "Hierarchy", "Logos", "Consistency", "Voice", "Emotion", "Audit"],
        "Scaling High-Growth Teams": ["Hiring", "Culture", "Scaling", "Interviewing", "Onboarding", "Dunbar", "Management", "Retention", "Safety", "OKRs"],
        "Executive Leadership & Decision Making": ["Strategy", "Tactics", "SWOT", "VRIO", "Decision Fatigue", "EQ", "Pareto", "Culture", "Vision", "Change"],
        "Digital Marketing": ["Content", "Pillars", "UVP", "ROI", "Analytics", "Distribution", "Discovery", "Automation", "Personas", "Engagement"]
    }
    for key in themes:
        if key.lower() in course_title.lower():
            return themes[key]
    return ["General Concepts", "Industry Trends", "Professional Skills"]

def populate_grand_knowledge_checks():
    courses = Course.objects.all()
    print(f"Starting Grand Knowledge Check Population for {courses.count()} courses...")
    
    for course in courses:
        topics = get_topics_for_course(course.title)
        print(f"--- Processing Course: {course.title} ---")
        
        for lesson in course.lessons.all():
            print(f"  Adding 20 questions to Lesson: {lesson.title}")
            
            # Create or get quiz for this lesson
            quiz, _ = Quiz.objects.get_or_create(
                lesson=lesson,
                defaults={'course': course, 'title': f"Knowledge Check: {lesson.title}", 'passing_score': 70}
            )
            
            # Reset questions
            Question.objects.filter(quiz=quiz).delete()
            
            for i in range(20):
                topic = random.choice(topics)
                q_type = random.choice(['mcq', 'tf', 'fib', 'sa'])
                
                # Question Logic (Templates)
                if q_type == 'mcq':
                    q_text = f"In the context of {lesson.title}, what is the primary role of {topic}?"
                    q = Question.objects.create(quiz=quiz, text=q_text, question_type='mcq', order=i)
                    Choice.objects.create(question=q, text=f"Optimizing the core {topic} framework", is_correct=True)
                    Choice.objects.create(question=q, text=f"Reducing the impact of {topic}", is_correct=False)
                    Choice.objects.create(question=q, text="None of the above", is_correct=False)
                
                elif q_type == 'tf':
                    q_text = f"True or False: {topic} is considered a fundamental pillar of {lesson.title}."
                    q = Question.objects.create(quiz=quiz, text=q_text, question_type='tf', order=i)
                    Choice.objects.create(question=q, text="True", is_correct=True)
                    Choice.objects.create(question=q, text="False", is_correct=False)
                
                elif q_type == 'fib':
                    q_text = f"The process of applying {topic} to the workflow is known as _________ implementation."
                    q = Question.objects.create(quiz=quiz, text=q_text, question_type='fib', order=i)
                    Choice.objects.create(question=q, text="Practical", is_correct=True)
                
                elif q_type == 'sa':
                    q_text = f"Briefly explain the significance of {topic} in modern {course.title}."
                    q = Question.objects.create(quiz=quiz, text=q_text, question_type='sa', order=i)
                    Choice.objects.create(question=q, text="Vital for scalability and professional results", is_correct=True)

    print("GRAND KNOWLEDGE CHECK POPULATION COMPLETE!")

if __name__ == "__main__":
    populate_grand_knowledge_checks()
