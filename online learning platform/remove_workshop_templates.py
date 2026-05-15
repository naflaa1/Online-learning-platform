import os
import django

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from courses.models import Resource

def remove_workshop_templates():
    print("Removing 'Workshop Template' from all lesson resources...")
    
    deleted_count, _ = Resource.objects.filter(title__icontains="Workshop Template").delete()
    
    print(f"Successfully removed {deleted_count} resource(s) titled 'Workshop Template'.")

if __name__ == "__main__":
    remove_workshop_templates()
