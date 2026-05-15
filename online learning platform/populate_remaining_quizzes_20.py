import os
import django

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from courses.models import Course, Lesson, Quiz, Question, Choice

def populate_remaining_quizzes_20():
    all_curriculum = {
        "Digital Banking Transformation": [
            ("What is the main driver of Digital Banking Transformation?", ["The need for physical branches", "Consumer demand for mobile-first experiences", "Reducing the use of internet"], 1),
            ("What is 'Open Banking'?", ["Leaving bank vaults open", "Exposing financial data to third-party providers via secure APIs", "Banks sharing employee lists"], 1),
            ("PSD2 is a regulation primarily focusing on:", ["Public Sector Data", "Payment services and secure data sharing in Europe", "Property Sales and Distribution"], 1),
            ("A 'TPP' in the context of Open Banking stands for:", ["Third-Party Provider", "Total Payment Process", "Technical Protocol Platform"], 0),
            ("What is 'Banking as a Service' (BaaS)?", ["Banks giving free advice", "Banks providing infrastructure to non-banks via APIs", "Automating teller machines"], 1),
            ("Which technology is critical for secure TPP authentication?", ["OAuth2 / OIDC", "Plaintext passwords", "Physical keys"], 0),
            ("A 'Challenger Bank' is typically:", ["A very old bank", "A new, digital-only bank competing with incumbents", "A bank that challenges laws"], 1),
            ("What is 'Frictionless' banking?", ["Banking without money", "Reducing steps and effort in customer journeys", "Banking without physical friction"], 1),
            ("In digital banking, 'Legacy Systems' refer to:", ["New cloud software", "Older, mainframe-based infrastructure", "Legal systems"], 1),
            ("A 'Super App' in finance is one that:", ["Only does payments", "Provides a ecosystem of multiple services (payments, shopping, investments)", "Is very large in file size"], 1),
            ("What is the primary risk of Open Banking?", ["Too many choices", "Data privacy and cybersecurity threats", "Banks making too much money"], 1),
            ("AI and Machine Learning are used in banking for:", ["Fraud detection and credit scoring", "Making the apps look green", "Answering phones only"], 0),
            ("A 'Neo Bank' is another term for:", ["A digital-only bank", "A bank in the matrix", "A bank that sells new products"], 0),
            ("What is 'SCA' (Strong Customer Authentication)?", ["Checking if a customer is tall", "Multi-factor authentication required for transactions", "A type of bank account"], 1),
            ("API 'Sandbox' environments are used by developers to:", ["Play with sand", "Test API integrations in a non-production environment", "Store data permanently"], 1),
            ("Cloud Computing helps banks to:", ["Scale infrastructure and reduce hardware costs", "Increase physical security", "Predict the weather"], 0),
            ("What is 'Blockchain' in banking used for?", ["Replacing all banks", "Distributed ledger for transparent and secure transactions", "Storing customer photos"], 1),
            ("Customer 'KYC' stands for:", ["Keep Your Cash", "Know Your Customer", "Knowledge Your Category"], 1),
            ("What is 'Embedded Finance'?", ["Burying money in the ground", "Financial services integrated into non-financial platforms (like Uber or Shopify)", "Finance for hardware companies"], 1),
            ("Digital transformation is primarily about:", ["Technology only", "Technology, culture, and business model shifts", "Buying new laptops"], 1),
        ],
        "Visual Storytelling & Brand Identity": [
            ("What is 'Visual Storytelling'?", ["Drawing pictures", "Using visual media to convey a brand's narrative and values", "Creating comic books"], 1),
            ("The 'Golden Ratio' is often used in design for:", ["Calculating profit", "Creating harmonious and pleasing layouts", "Measuring paper weight"], 1),
            ("In branding, 'Primary Colors' are used to:", ["Fill space", "Establish immediate brand recognition", "Save on printing ink"], 1),
            ("What is a 'Style Guide'?", ["A book about fashion", "A document outlining a brand's visual and verbal standards", "A list of cool websites"], 1),
            ("Typography in branding should reflect:", ["The latest trend only", "The brand's personality and tone", "The designer's favorite font"], 1),
            ("A 'Moodboard' is used to:", ["Track employee feelings", "Communicate the visual direction and aesthetic of a project", "Plan a vacation"], 1),
            ("What is 'White Space' in design?", ["Wasted space", "Empty space used to improve focus and balance", "Space that must be white"], 1),
            ("Logo 'Scalability' means:", ["The logo looks good at any size", "The logo is expensive", "The logo has scales like a fish"], 0),
            ("Color 'Psychology' in branding analyzes:", ["How colors affect human behavior and perception", "The chemical makeup of paint", "The price of color ink"], 0),
            ("What is a 'Sub-brand'?", ["A fake brand", "A secondary brand under a parent identity", "A brand for submarines"], 1),
            ("In visual storytelling, 'Contrast' is used to:", ["Make things match", "Create emphasis and visual hierarchy", "Hide details"], 1),
            ("What is 'Iconography'?", ["The study of icons", "A set of visual symbols used in a brand's UI and marketing", "Painting religious icons"], 1),
            ("Brand 'Consistency' means:", ["Using different logos every day", "Maintaining the same visual and verbal identity across all touchpoints", "Posting at the same time every day"], 1),
            ("A 'Tagline' is:", ["A price tag", "A short, memorable phrase representing a brand's core value", "A social media hashtag"], 1),
            ("What is the '60-30-10' rule for colors?", ["A way to save 60%", "A balance rule for Primary, Secondary, and Accent colors", "The ratio of images to text"], 1),
            ("Visual 'Hierarchy' guides the user's eye to:", ["The least important thing", "The most important information first", "The bottom of the page"], 1),
            ("What is a 'Favicon'?", ["A favorite icon", "The small icon displayed in a browser tab", "A very large logo"], 1),
            ("Brand 'Voice' refers to:", ["The sound of the CEO", "The personality and style of communication used by a brand", "The volume of the ads"], 1),
            ("Vector graphics are preferred for logos because:", ["They are colorful", "They can be scaled infinitely without losing quality", "They are small files"], 1),
            ("What is a 'Brand Audit'?", ["A tax inspection", "A comprehensive review of a brand's current market position and identity", "Counting the number of logos"], 1),
        ],
        "Scaling High-Growth Teams": [
            ("What is the primary challenge of 'Scaling' a team?", ["Hiring more people", "Maintaining culture and efficiency as headcount grows", "Buying more desks"], 1),
            ("A 'Scalable Interview Loop' is:", ["A loop that never ends", "A standardized, repeatable process for evaluating candidates", "A video interview"], 1),
            ("What is 'Hiring for Cultural Add' vs 'Cultural Fit'?", ["Hiring people exactly like you", "Hiring people who bring new perspectives while sharing core values", "Hiring based on hobbies"], 1),
            ("A 'Rubric' in hiring is used to:", ["Calculate salaries", "Evaluate candidates objectively against specific criteria", "Write job descriptions"], 1),
            ("What is 'Onboarding'?", ["Getting on a boat", "The process of integrating a new employee into the company", "Firing an employee"], 1),
            ("The 'Dunbar Number' (around 150) suggests that:", ["Companies should never exceed 150 people", "Maintaining close relationships becomes harder as a group grows beyond 150", "150 is the perfect salary"], 1),
            ("What is 'Span of Control'?", ["Controlling the office temp", "The number of direct reports a manager has", "The length of a work day"], 1),
            ("A 'Hierarchical' structure is characterized by:", ["No managers", "Clear layers of management and authority", "Everyone being equal"], 1),
            ("What is a 'Matrix' organization?", ["A company in the matrix", "A structure where employees report to multiple managers (e.g., functional and project)", "A company that makes movies"], 1),
            ("Employee 'Retention' measures:", ["How much employees remember", "The ability of a company to keep its employees over time", "The size of the office"], 1),
            ("Psychological Safety is the belief that:", ["The office is safe", "One can speak up and take risks without fear of negative consequences", "The job is permanent"], 1),
            ("What is 'OKRs' stand for?", ["Objectives and Key Results", "Only Keep Resources", "Office Key Rules"], 0),
            ("A 'Candidate Experience' refers to:", ["The candidate's past jobs", "The candidate's perception of the company during the hiring process", "The candidate's degree"], 1),
            ("What is 'Talent Branding'?", ["Naming your employees", "The company's reputation as a place to work", "Buying brands"], 1),
            ("An 'ATS' stands for:", ["Applicant Tracking System", "Application Total Score", "Automated Task Scheduler"], 0),
            ("Bias in hiring can be reduced by:", ["Interviewing only friends", "Standardizing questions and using diverse panels", "Reading resumes faster"], 1),
            ("What is 'Remote-First' culture?", ["No one works in an office", "Designing work processes around remote employees as the primary mode", "Only hiring people from far away"], 1),
            ("Micro-management usually leads to:", ["High productivity", "Decreased morale and innovation", "Better team bonding"], 1),
            ("A 'Town Hall' meeting is used for:", ["Voting for a mayor", "Transparent company-wide communication from leadership", "Celebrating birthdays only"], 1),
            ("Scaling too fast without infrastructure often results in:", ["Massive success", "Operational 'Debt' and burnout", "Lower taxes"], 1),
        ],
        "Executive Leadership & Decision Making": [
            ("What is 'Strategic' vs 'Tactical' decision making?", ["Long-term vs Short-term focus", "Big vs Small budget", "Hard vs Easy choices"], 0),
            ("A 'VRIO' framework analyzes:", ["Employee performance", "The competitive advantage of a resource (Value, Rarity, Imitability, Organization)", "Company finances only"], 1),
            ("What is 'Emotional Intelligence' (EQ) in leadership?", ["Being very emotional", "The ability to recognize and manage your own emotions and those of others", "Taking high-iq tests"], 1),
            ("The 'Pareto Principle' (80/20 rule) suggests that:", ["80% of employees do 20% of work", "80% of results come from 20% of efforts", "You should work 80 hours a week"], 1),
            ("What is 'Decision Fatigue'?", ["Getting tired from physical work", "The declining quality of decisions made by an individual after a long session of decision-making", "Being bored of meetings"], 1),
            ("A 'SWOT' analysis stands for:", ["Strengths, Weaknesses, Opportunities, Threats", "Sales, Work, Operations, Tasks", "Success, Wealth, Optimization, Training"], 0),
            ("What is 'Servant Leadership'?", ["Leadership based on serving the needs of the team", "Hiring many servants", "Following every rule exactly"], 0),
            ("In decision making, 'Confirmation Bias' is the tendency to:", ["Confirm every appointment", "Favor information that confirms pre-existing beliefs", "Tell the truth"], 1),
            ("A 'Vision Statement' describes:", ["What the company did last year", "The desired future state and purpose of the organization", "The product features"], 1),
            ("What is 'Conflict Resolution'?", ["Winning every argument", "The process of resolving a dispute or disagreement", "Firing anyone who disagrees"], 1),
            ("Delegation is important because it:", ["Makes the leader lazy", "Empowers the team and allows the leader to focus on strategy", "Saves money"], 1),
            ("What is 'Change Management'?", ["Managing petty cash", "The approach to transitioning individuals and teams to a desired future state", "Changing the office layout"], 1),
            ("A 'Transformational Leader' is one who:", ["Moves from one office to another", "Inspires and motivates followers to achieve extraordinary outcomes", "Changes the company name"], 1),
            ("What is 'KPI'?", ["Key Performance Indicator", "Keep People Informed", "Knowledge Per Item"], 0),
            ("Strategic 'Moats' refer to:", ["Ditches around the office", "Sustainable competitive advantages that protect a business from competitors", "The company's social media presence"], 1),
            ("A 'Balanced Scorecard' measures performance across:", ["Financial metrics only", "Financial, customer, internal process, and growth perspectives", "Employee hours only"], 1),
            ("What is 'Authentic Leadership'?", ["Leadership that is fake", "Leading in a way that is true to one's own values and personality", "Always telling the absolute truth without filter"], 1),
            ("The 'Sunk Cost Fallacy' is the tendency to:", ["Invest in underwater projects", "Continue an endeavor because of previously invested resources, regardless of current utility", "Buy expensive things"], 1),
            ("What is 'Executive Presence'?", ["Having a nice office", "The ability to project confidence, poise, and authority", "Being present in every meeting"], 1),
            ("Corporate 'Culture' is often defined as:", ["The company's art collection", "'How we do things around here' (shared values and behaviors)", "The location of the headquarters"], 1),
        ]
    }

    print("Populating 20 questions for the remaining courses...")

    for course_title, questions_data in all_curriculum.items():
        try:
            course = Course.objects.get(title__icontains=course_title)
            print(f"Processing: {course.title}")
            
            lesson = course.lessons.all().last()
            
            quiz, created = Quiz.objects.get_or_create(
                lesson=lesson,
                defaults={'course': course, 'title': f"Final Assessment: {course.title}", 'passing_score': 70}
            )
            
            Question.objects.filter(quiz=quiz).delete()
            
            for q_text, choices, correct_idx in questions_data:
                q = Question.objects.create(quiz=quiz, text=q_text)
                for idx, c_text in enumerate(choices):
                    Choice.objects.create(question=q, text=c_text, is_correct=(idx == correct_idx))
            
            print(f"  Added 20 questions to {course.title}")
        except Course.DoesNotExist:
            print(f"  Course not found: {course_title}")

if __name__ == "__main__":
    populate_remaining_quizzes_20()
    print("ALL REMAINING TARGETED QUIZZES NOW HAVE 20 UNIQUE QUESTIONS!")
