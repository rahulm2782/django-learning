from django.db import models
from django.conf import settings

class Job(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    company = models.CharField(max_length=200)
    location = models.CharField(max_length=200)
    posted_at = models.DateTimeField(auto_now_add=True)
    is_remote = models.BooleanField(default=False)
    salary = models.IntegerField(null=True, blank=True)
    recruiter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='jobs',
        null=True,  # Allow null for existing records
        blank=True  # Allow blank in forms
    )
    

    def __str__(self):
        return self.title
