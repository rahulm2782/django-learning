import os
import django

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'jobboard.settings')
django.setup()

# Import models after Django is set up
from jobs.models import Job

# Create a job
job = Job.objects.create(
    title="Backend Developer",
    description="Work with Django",
    company="TechCorp",
    location="Remote",
    is_remote=True,
    salary=60000
)

# Filter jobs
Job.objects.filter(is_remote=True)
Job.objects.filter(salary__gt=50000)
