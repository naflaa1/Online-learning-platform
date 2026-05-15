import os
import django

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from courses.models import Course
from django.db.models import Count

def deduplicate():
    # Find titles that appear more than once
    duplicate_titles = Course.objects.values('title').annotate(count=Count('id')).filter(count__gt=1)
    
    total_deleted = 0
    print(f"Found {len(duplicate_titles)} duplicate titles.")
    
    for entry in duplicate_titles:
        title = entry['title']
        # Get all courses with this title, ordered by ID
        courses = Course.objects.filter(title=title).order_by('id')
        
        # Keep the first one (lowest ID)
        to_keep = courses[0]
        # Get the IDs of the ones to delete
        to_delete_ids = [c.id for c in courses[1:]]
        
        print(f"Processing '{title}': Keeping ID {to_keep.id}, deleting IDs {to_delete_ids}")
        
        # Delete the duplicates
        deleted_count, _ = Course.objects.filter(id__in=to_delete_ids).delete()
        total_deleted += deleted_count
        
    print(f"\nSuccessfully deleted {total_deleted} duplicate courses.")

if __name__ == "__main__":
    deduplicate()
