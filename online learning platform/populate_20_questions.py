import os
import django

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from courses.models import Course, Lesson, Quiz, Question, Choice

def add_20_questions():
    course_title = "Zero to Hero: Digital Marketing"
    lesson_title = "Closing Thoughts & Networking"
    
    try:
        course = Course.objects.get(title__icontains=course_title)
        lesson = Lesson.objects.get(course=course, title__icontains=lesson_title)
        
        # Get or create quiz
        quiz, created = Quiz.objects.get_or_create(
            lesson=lesson,
            defaults={'course': course, 'title': f"Final Assessment: {course.title}", 'passing_score': 70}
        )
        
        # Clear existing questions to make room for the new set of 20
        Question.objects.filter(quiz=quiz).delete()
        
        questions_data = [
            ("What is the primary goal of a Content Pillar?", ["To post as much as possible", "To provide a structured foundation for topics", "To hide content from competitors"], 1),
            ("Which metric best measures the long-term trust of an audience?", ["Number of likes", "Repeat engagement & retention", "Number of followers"], 1),
            ("What does ROI stand for in digital marketing?", ["Return on Investment", "Reach of Image", "Retention of Interest"], 0),
            ("In a 'Discovery' cycle, what is the first step?", ["Posting content", "Audience research & analysis", "Deleting old posts"], 1),
            ("What is an 'Anchor' piece of content?", ["A short tweet", "A deep, high-value comprehensive piece", "A random photo"], 1),
            ("Why is 'repurposing' content considered efficient?", ["It requires zero effort", "It extracts multiple assets from one core piece", "It confuses the audience"], 1),
            ("A 'Unique Value Proposition' (UVP) helps a brand to:", ["Charge more than anyone else", "Differentiate itself from competitors", "Use more colors in its logo"], 1),
            ("Which of these is a 'Scalable' content practice?", ["Writing every post individually 10 minutes before", "Using templates and automated scheduling", "Only posting when inspired"], 1),
            ("What is 'Brand Authority'?", ["The legal right to use a name", "The level of trust and expertise perceived by the audience", "The number of employees in a company"], 1),
            ("The 'Audience First' approach means:", ["Talking about your product's price immediately", "Solving a specific problem for your persona", "Asking everyone to follow you"], 1),
            ("Why should you move followers to an email list?", ["Because email is free", "To own your audience and reduce platform risk", "Because social media is shutting down"], 1),
            ("What is 'Batching' in content creation?", ["Creating content for one day at a time", "Grouping similar tasks to create multiple assets at once", "Hiring 10 different people"], 1),
            ("An 'Audience Persona' is:", ["A fictional profile of your ideal customer", "A list of all your followers", "The CEO of the company"], 0),
            ("What is the '30-Day Plan' intended to do?", ["Help you quit social media", "Build immediate implementation momentum", "Replace your long-term strategy"], 1),
            ("In content strategy, 'Discovery' refers to:", ["Finding new hashtags", "Understanding audience needs and market gaps", "Scrolling through TikTok for 2 hours"], 1),
            ("Which platform logic prioritizes 'Distribution'?", ["The algorithm matching content to interested users", "The storage limit of the platform", "The color of the app icon"], 0),
            ("What is 'Content Analysis' used for?", ["To criticize other creators", "To understand what worked and refine future tactics", "To count how many emojis were used"], 1),
            ("A 'Lead Magnet' is used to:", ["Repel bad customers", "Incentivize users to join an email list", "Make content look shiny"], 1),
            ("Systematizing content creation helps avoid:", ["Making money", "Burnout and inconsistency", "Learning new tools"], 1),
            ("The UVP should ideally answer which question?", ["How much does it cost?", "Why should I choose you over others?", "Where is your office located?"], 1),
        ]
        
        for q_text, choices, correct_idx in questions_data:
            q = Question.objects.create(quiz=quiz, text=q_text)
            for idx, c_text in enumerate(choices):
                Choice.objects.create(question=q, text=c_text, is_correct=(idx == correct_idx))
                
        print(f"Successfully added 20 questions to the quiz: {quiz.title}")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    add_20_questions()
