import os
import django
import random

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from courses.models import Course, Quiz, Question, Choice

QUESTIONS_POOL = {
    'Programming': [
        {
            'text': 'What is the primary purpose of a "variable" in programming?',
            'choices': [
                ('To store data values', True),
                ('To create a loop', False),
                ('To print text to the console', False),
                ('To define a function', False)
            ]
        },
        {
            'text': 'Which of the following is a "boolean" value?',
            'choices': [
                ('True', True),
                ('123', False),
                ('"Hello"', False),
                ('3.14', False)
            ]
        },
        {
            'text': 'What does "IDE" stand for?',
            'choices': [
                ('Integrated Development Environment', True),
                ('Internal Data Engine', False),
                ('Interactive Design Element', False),
                ('Integrated Debugging Tool', False)
            ]
        },
        {
            'text': 'Which operator is used for "equality" in most programming languages?',
            'choices': [
                ('==', True),
                ('=', False),
                ('!=', False),
                ('+', False)
            ]
        },
        {
            'text': 'What is a "syntax error"?',
            'choices': [
                ('A mistake in the structure of the code', True),
                ('A mistake in the logic of the code', False),
                ('An error that occurs during program execution', False),
                ('A hardware failure', False)
            ]
        },
        {
            'text': 'What is a "function" in programming?',
            'choices': [
                ('A reusable block of code that performs a specific task', True),
                ('A type of loop that repeats code', False),
                ('A variable that stores numbers', False),
                ('A way to comment in code', False)
            ]
        },
        {
            'text': 'What does "DRY" stand for in programming?',
            'choices': [
                ('Do not Repeat Yourself', True),
                ('Data Range Yardstick', False),
                ('Dynamic Runtime Yield', False),
                ('Debug Routine Yield', False)
            ]
        },
        {
            'text': 'Which of these is a valid way to store multiple values?',
            'choices': [
                ('Array/List', True),
                ('Integer', False),
                ('String', False),
                ('Boolean', False)
            ]
        },
        {
            'text': 'What is "debugging"?',
            'choices': [
                ('The process of finding and fixing errors in code', True),
                ('Writing comments in code', False),
                ('Organizing code files', False),
                ('Backing up your project', False)
            ]
        },
        {
            'text': 'What is "version control"?',
            'choices': [
                ('A system that tracks changes to code over time', True),
                ('A method of organizing files', False),
                ('A way to speed up compilation', False),
                ('A programming language feature', False)
            ]
        }
    ],
    'Data Science': [
        {
            'text': 'What is the most common library for data manipulation in Python?',
            'choices': [
                ('Pandas', True),
                ('Flask', False),
                ('Django', False),
                ('Requests', False)
            ]
        },
        {
            'text': 'What type of machine learning uses labeled data?',
            'choices': [
                ('Supervised Learning', True),
                ('Unsupervised Learning', False),
                ('Reinforcement Learning', False),
                ('Deep Learning', False)
            ]
        },
        {
            'text': 'What does "Standard Deviation" measure?',
            'choices': [
                ('The amount of variation or dispersion in a set of values', True),
                ('The average value of a dataset', False),
                ('The middle value of a dataset', False),
                ('The most frequent value in a dataset', False)
            ]
        },
        {
            'text': 'What is a "Linear Regression" model used for?',
            'choices': [
                ('Predicting a continuous numerical value', True),
                ('Classifying items into categories', False),
                ('Grouping similar data points', False),
                ('Reducing the number of dimensions in data', False)
            ]
        },
        {
            'text': 'In SQL, which clause is used to filter records?',
            'choices': [
                ('WHERE', True),
                ('ORDER BY', False),
                ('GROUP BY', False),
                ('LIMIT', False)
            ]
        },
        {
            'text': 'What does "EDA" stand for in data science?',
            'choices': [
                ('Exploratory Data Analysis', True),
                ('Elementary Data Application', False),
                ('Enterprise Data Architecture', False),
                ('Error Detection Algorithm', False)
            ]
        },
        {
            'text': 'What is "overfitting" in machine learning?',
            'choices': [
                ('When a model learns the training data too well and performs poorly on new data', True),
                ('When a model fails to learn the patterns in data', False),
                ('When there is insufficient training data', False),
                ('When the model architecture is too simple', False)
            ]
        },
        {
            'text': 'Which visualization tool is commonly used for data science in Python?',
            'choices': [
                ('matplotlib', True),
                ('Angular', False),
                ('Bootstrap', False),
                ('Tailwind', False)
            ]
        },
        {
            'text': 'What is "clustering" in machine learning?',
            'choices': [
                ('Grouping similar data points without predefined labels', True),
                ('Organizing data in a database', False),
                ('Predicting continuous values', False),
                ('Creating categories for classification', False)
            ]
        },
        {
            'text': 'What does "feature engineering" involve?',
            'choices': [
                ('Creating new features from raw data to improve model performance', True),
                ('Building the physical infrastructure for a data center', False),
                ('Training multiple models simultaneously', False),
                ('Storing data in a distributed system', False)
            ]
        }
    ],
    'Design': [
        {
            'text': 'What does "UI" stand for in web design?',
            'choices': [
                ('User Interface', True),
                ('Universal Identity', False),
                ('User Interaction', False),
                ('Unit Integration', False)
            ]
        },
        {
            'text': 'Which color model is primarily used for digital screens?',
            'choices': [
                ('RGB', True),
                ('CMYK', False),
                ('Pantone', False),
                ('RYB', False)
            ]
        },
        {
            'text': 'What is "Typography"?',
            'choices': [
                ('The art and technique of arranging type', True),
                ('The study of color harmony', False),
                ('The process of creating wireframes', False),
                ('The method of photographic editing', False)
            ]
        },
        {
            'text': 'What is the purpose of a "Wireframe"?',
            'choices': [
                ('To show the basic structure and layout of a page', True),
                ('To decide on the final color palette', False),
                ('To write the underlying code', False),
                ('To create high-resolution graphics', False)
            ]
        },
        {
            'text': 'What does "UX" stand for?',
            'choices': [
                ('User Experience', True),
                ('Universal Excellence', False),
                ('Unit Exchange', False),
                ('User Expression', False)
            ]
        },
        {
            'text': 'What is "whitespace" in design?',
            'choices': [
                ('Empty space around elements to improve layout clarity', True),
                ('A color that is pure white', False),
                ('Background images on websites', False),
                ('Unused web server capacity', False)
            ]
        },
        {
            'text': 'What is the "rule of thirds" in design?',
            'choices': [
                ('Dividing a composition into 9 parts for balanced visual layout', True),
                ('Using only three colors in a design', False),
                ('Creating designs for three different screen sizes', False),
                ('Limiting content to three paragraphs', False)
            ]
        },
        {
            'text': 'What does "contrast" achieve in design?',
            'choices': [
                ('Makes elements stand out and improves readability', True),
                ('Adds texture to a design', False),
                ('Reduces the number of colors used', False),
                ('Increases the file size of images', False)
            ]
        },
        {
            'text': 'What is a "prototype" in design?',
            'choices': [
                ('An interactive mockup of a design before final development', True),
                ('The final code for a website', False),
                ('A static image of a design', False),
                ('A collection of design assets', False)
            ]
        },
        {
            'text': 'What does "accessibility" in design mean?',
            'choices': [
                ('Designing so that people with disabilities can use the product', True),
                ('Making a website faster to load', False),
                ('Using trendy design patterns', False),
                ('Reducing the cost of production', False)
            ]
        }
    ],
    'Business': [
        {
            'text': 'What does "ROI" stand for?',
            'choices': [
                ('Return on Investment', True),
                ('Rate of Income', False),
                ('Risk of Interest', False),
                ('Revenue over Inflation', False)
            ]
        },
        {
            'text': 'What is a "Market Segment"?',
            'choices': [
                ('A group of people sharing one or more characteristics', True),
                ('The total value of a company', False),
                ('A physical location for a store', False),
                ('A type of financial report', False)
            ]
        },
        {
            'text': 'What is the primary goal of "Marketing"?',
            'choices': [
                ('To communicate value to customers', True),
                ('To record financial transactions', False),
                ('To hire new employees', False),
                ('To develop new software', False)
            ]
        },
        {
            'text': 'What does "KPI" stand for?',
            'choices': [
                ('Key Performance Indicator', True),
                ('Keyword Price Inflation', False),
                ('Knowledge Process Integration', False),
                ('Key Product Inventory', False)
            ]
        },
        {
            'text': 'What is "Entrepreneurship"?',
            'choices': [
                ('The activity of setting up a business, taking on financial risks', True),
                ('The process of managing a large corporation', False),
                ('The study of ancient economies', False),
                ('The practice of government regulation', False)
            ]
        },
        {
            'text': 'What does "B2B" stand for?',
            'choices': [
                ('Business to Business', True),
                ('Buy to Borrow', False),
                ('Back to Basics', False),
                ('Business by Budget', False)
            ]
        },
        {
            'text': 'What is "brand loyalty"?',
            'choices': [
                ('A customer\'s commitment to repeatedly purchase from the same brand', True),
                ('A legal contract between companies', False),
                ('The number of employees in a company', False),
                ('The cost of producing a product', False)
            ]
        },
        {
            'text': 'What does "revenue" mean?',
            'choices': [
                ('Total income generated by a business from sales', True),
                ('The cost of running a business', False),
                ('Profit after taxes', False),
                ('The number of customers served', False)
            ]
        },
        {
            'text': 'What is a "business model"?',
            'choices': [
                ('The plan of how a company creates, delivers, and captures value', True),
                ('A physical representation of a company', False),
                ('A fashion concept in business', False),
                ('A person who represents a brand', False)
            ]
        },
        {
            'text': 'What does "SWOT" analysis include?',
            'choices': [
                ('Strengths, Weaknesses, Opportunities, Threats', True),
                ('Sales, Workflow, Objectives, Timeline', False),
                ('Strategy, Work, Organization, Tactics', False),
                ('Sustainable, Winners, Outcomes, Targets', False)
            ]
        }
    ]
}

def populate():
    courses = Course.objects.all()
    print(f"Found {courses.count()} courses.")
    
    for course in courses:
        # Avoid creating duplicate quizzes
        if course.quizzes.exists():
            print(f"Skipping '{course.title}' (already has quiz).")
            continue
            
        category_name = course.category.name
        # Fallback to Programming if category not in pool
        questions_data = QUESTIONS_POOL.get(category_name, QUESTIONS_POOL['Programming'])
        
        quiz = Quiz.objects.create(
            course=course,
            title=f"Final Assessment: {course.title}",
            description=f"Test your knowledge of {course.title} and earn your certificate!",
            passing_score=80
        )
        
        for i, q_data in enumerate(questions_data):
            question = Question.objects.create(
                quiz=quiz,
                text=q_data['text'],
                order=i+1
            )
            
            # Shuffle choices
            choices = list(q_data['choices'])
            random.shuffle(choices)
            
            for ch_text, is_correct in choices:
                Choice.objects.create(
                    question=question,
                    text=ch_text,
                    is_correct=is_correct
                )
        
        print(f"Added quiz to '{course.title}' with {len(questions_data)} questions.")

if __name__ == '__main__':
    populate()
    print("Population complete!")
