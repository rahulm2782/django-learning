from django.urls import path 
from . import views

urlpatterns = [
    path('api/jobs/', views.job_list_create, name='job-list-create'),
    path('api/jobs/<int:pk>/', views.job_detail, name='job-detail')
]