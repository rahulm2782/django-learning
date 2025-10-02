from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status
from .models import Job
from .serializers import JobSerializer
from django.db.models import Q
from rest_framework.permissions import IsAuthenticated, BasePermission
from rest_framework.exceptions import PermissionDenied

class IsRecruiter(BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_recruiter


@api_view(['GET', 'POST'])
def job_list_create(request):
    if request.method == 'GET':
        jobs = Job.objects.all()
        # Filtering
        location = request.GET.get("location")
        company = request.GET.get("company")
        title = request.GET.get("title")
        min_salary = request.GET.get("min_salary")
        keyword = request.GET.get("search")
        if keyword:
            jobs = jobs.filter(
                Q(title__icontains=keyword) | Q(description__icontains=keyword)
            )
        if location:
            jobs = jobs.filter(location__icontains=location)
        if company:
            jobs = jobs.filter(company__icontains=company)
        if title:
            jobs = jobs.filter(title__icontains=title)
        if min_salary:
            try:
                jobs = jobs.filter(salary__isnull=False, salary__gte=int(min_salary))
            except ValueError:
                pass
        jobs = jobs.order_by('-posted_at')
        serializer = JobSerializer(jobs, many=True)
        return Response(serializer.data)

    elif request.method == 'POST':
        if not request.user.is_authenticated:
            return Response({"error": "Authentication required"}, status=status.HTTP_401_UNAUTHORIZED)
        if not request.user.is_recruiter:
            return Response({"error": "Only recruiters can post jobs"}, status=status.HTTP_403_FORBIDDEN)
        serializer = JobSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    
@api_view(['GET', 'PUT','PATCH', 'DELETE'])
def job_detail(request, pk):
    try:
        job = Job.objects.get(pk=pk)
    except Job.DoesNotExist:
        return Response({"error": "Job not found"}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = JobSerializer(job)
        return Response(serializer.data)

    # Check authentication for modify/delete operations
    if request.method in ['PUT', 'PATCH', 'DELETE']:
        if not request.user.is_authenticated:
            return Response({"error": "Authentication required"}, status=status.HTTP_401_UNAUTHORIZED)
        if not request.user.is_recruiter:
            return Response({"error": "Only recruiters can modify jobs"}, status=status.HTTP_403_FORBIDDEN)
        # Check if the user owns this job
        if job.recruiter and job.recruiter != request.user:
            return Response({"error": "You can only modify your own job posts"}, 
                          status=status.HTTP_403_FORBIDDEN)

    if request.method in ['PUT', 'PATCH']:
        serializer = JobSerializer(
            job,
            data=request.data,
            partial=(request.method=="PATCH"),
            context={'request': request}
        )
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'DELETE':
        job.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)



