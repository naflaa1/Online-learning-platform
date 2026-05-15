import os
import django

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from courses.models import Course, Lesson

def update_recap_lesson():
    course_title = "Zero to Hero: Digital Marketing"
    lesson_title = "Closing Thoughts & Networking"
    
    try:
        course = Course.objects.get(title__icontains=course_title)
        lesson = Lesson.objects.get(course=course, title__icontains=lesson_title)
        
        content = """
<div class="premium-lesson-content">
    <section class="recap mb-5">
        <h3 class="fw-bold text-dark mb-4 border-bottom pb-2">1. The Strategic Recap</h3>
        <p class="text-muted fs-5 mb-4">
            <strong>From Zero to Hero:</strong> You have moved from random posting to a structured system that utilizes content pillars, audience personas, and a clear unique value proposition (UVP).
        </p>
        <p class="text-muted fs-5">
            <strong>The Content Engine:</strong> Success is not about a single viral post, but about building a repeatable cycle of Discovery, Creation, Distribution, and Analysis.
        </p>
    </section>

    <div class="p-4 bg-primary bg-opacity-10 rounded-4 border-start border-primary border-4 mb-5">
        <h3 class="fw-bold text-primary mb-4">2. Core Takeaways from the Course</h3>
        <ul class="list-group list-group-flush bg-transparent">
            <li class="list-group-item bg-transparent border-0 px-0">
                <i class="bi bi-check2-circle text-success me-2"></i><strong>Quality > Quantity:</strong> Consistent, high-value content builds more trust than daily low-quality noise.
            </li>
            <li class="list-group-item bg-transparent border-0 px-0">
                <i class="bi bi-check2-circle text-success me-2"></i><strong>The Power of Repurposing:</strong> One strong "Anchor" piece can fuel your entire social media presence for a week when broken into micro-assets.
            </li>
            <li class="list-group-item bg-transparent border-0 px-0">
                <i class="bi bi-check2-circle text-success me-2"></i><strong>Audience First:</strong> Always create content that solves a problem or fulfills a need for your specific persona rather than talking only about yourself.
            </li>
        </ul>
    </div>

    <section class="sustainability mb-5">
        <h3 class="fw-bold text-dark mb-4">3. Long-Term Sustainability</h3>
        <div class="row g-4">
            <div class="col-md-4">
                <div class="p-3 bg-light rounded-4 h-100">
                    <h6 class="fw-bold">Systematize</h6>
                    <p class="small text-muted mb-0">Use calendars and batching to avoid burnout.</p>
                </div>
            </div>
            <div class="col-md-4">
                <div class="p-3 bg-light rounded-4 h-100">
                    <h6 class="fw-bold">Own Your Audience</h6>
                    <p class="small text-muted mb-0">Prioritize moving followers to an email list or community platform you control.</p>
                </div>
            </div>
            <div class="col-md-4">
                <div class="p-3 bg-light rounded-4 h-100">
                    <h6 class="fw-bold">Evolution</h6>
                    <p class="small text-muted mb-0">Stay flexible and adapt your tactics as platform algorithms change.</p>
                </div>
            </div>
        </div>
    </section>

    <section class="glossary p-4 bg-dark text-light rounded-4 mb-5 shadow">
        <h3 class="fw-bold text-info mb-4">4. Technical Glossary for Your Notes</h3>
        <ul class="list-unstyled mb-0">
            <li class="mb-3">
                <span class="text-info fw-bold">ROI (Return on Investment):</span> 
                <span class="text-light-50 small d-block">Measuring the profit generated from your content efforts compared to the time and money spent.</span>
            </li>
            <li class="mb-3">
                <span class="text-info fw-bold">Scalability:</span> 
                <span class="text-light-50 small d-block">The ability to increase your content output or reach without a proportional increase in effort.</span>
            </li>
            <li class="mb-0">
                <span class="text-info fw-bold">Brand Authority:</span> 
                <span class="text-light-50 small d-block">The level of trust and expertise your audience associates with your name or business.</span>
            </li>
        </ul>
    </section>

    <section class="action-item p-4 border border-dashed rounded-4 mb-5 border-primary">
        <h3 class="fw-bold text-dark mb-3">5. Final Action Item</h3>
        <p class="mb-3 text-muted"><strong>The 30-Day Plan:</strong> Set one clear goal for the next month (e.g., "Post 2 high-quality videos per week").</p>
        <p class="mb-0 text-muted"><strong>Implementation:</strong> Use the calendar you built in Lesson 3 and the data insights from Lesson 4 to start your first strategic campaign today.</p>
    </section>
</div>
"""
        lesson.content = content
        lesson.save()
        print(f"Updated lesson: {lesson.title}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    update_recap_lesson()
