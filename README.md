# Django Job Board Application - Complete Tutorial

## 🚀 Project Overview

This is a complete Django REST API for a job board application that allows recruiters to post jobs and job seekers to search and view them. The application demonstrates modern Django development practices including authentication, permissions, and API design.

**Live Features:**
- ✅ User Registration & Login
- ✅ JWT Token Authentication
- ✅ Job Posting (Recruiters Only)
- ✅ Job Search & Filtering
- ✅ Role-based Permissions
- ✅ Secure API Endpoints

---

## 📋 Table of Contents

1. [Django Fundamentals](#django-fundamentals)
2. [Project Setup](#project-setup)
3. [Database Models](#database-models)
4. [Authentication System](#authentication-system)
5. [API Endpoints](#api-endpoints)
6. [Permissions & Security](#permissions--security)
7. [Testing the API](#testing-the-api)
8. [Common Django Patterns](#common-django-patterns)
9. [Best Practices](#best-practices)

---

## 🎯 Django Fundamentals

### What is Django?
Django is a high-level Python web framework that encourages rapid development and clean, pragmatic design. It follows the "batteries included" philosophy - it comes with many built-in features.

### Key Django Concepts Used in This Project

#### 1. **Models** - Database Tables
Models define your data structure. Django automatically creates database tables from your models.

#### 2. **Views** - Business Logic
Views handle requests and return responses. In REST APIs, views process data and return JSON.

#### 3. **URLs** - Route Mapping
URLs map web addresses to specific views.

#### 4. **Serializers** - Data Conversion
Serializers convert complex data types (like Django models) to JSON and vice versa.

#### 5. **Migrations** - Database Schema Changes
Migrations track and apply database schema changes safely.

---

## 🛠️ Project Setup

### Step 1: Create Django Project

```bash
# Install Django
pip install django djangorestframework djangorestframework-simplejwt

# Create project
django-admin startproject jobboard .

# Create apps
python manage.py startapp accounts
python manage.py startapp jobs
```

**Why separate apps?**
- `accounts`: Handles user management and authentication
- `jobs`: Handles job listings and related functionality
- **Separation of concerns** - each app has a specific responsibility

### Step 2: Configure Settings

```python
# jobboard/settings.py
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',           # Django REST Framework
    'rest_framework_simplejwt', # JWT Authentication
    'accounts',                 # Our custom user app
    'jobs',                     # Our jobs app
]

# JWT Configuration
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=60),  # 1 hour
    'REFRESH_TOKEN_LIFETIME': timedelta(days=1),     # 1 day
}

# Custom User Model
AUTH_USER_MODEL = 'accounts.User'
```

**Why JWT?**
- Stateless authentication (no server-side sessions)
- Secure token-based auth for APIs
- Industry standard for modern web apps

---

## 🗄️ Database Models

### Custom User Model

```python
# accounts/models.py
from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    is_recruiter = models.BooleanField(default=False)
    is_jobseeker = models.BooleanField(default=True)

    def __str__(self):
        return self.username
```

**Why custom user model?**
- Extends Django's built-in user with additional fields
- `is_recruiter`: Controls who can post jobs
- `is_jobseeker`: Default role for new users
- **Must be defined before first migration**

### Job Model

```python
# jobs/models.py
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
        null=True,  # For existing data
        blank=True
    )

    def __str__(self):
        return self.title
```

**Why ForeignKey?**
- Links each job to its creator
- `on_delete=models.CASCADE`: Delete jobs when recruiter is deleted
- `related_name='jobs'`: Access recruiter's jobs via `user.jobs.all()`

---

## 🔐 Authentication System

### JWT Token Flow

1. **Registration**: Create new user account
2. **Login**: Get access + refresh tokens
3. **API Access**: Use access token in Authorization header
4. **Token Refresh**: Get new access token when it expires

### Registration Endpoint

```python
# accounts/views.py
@api_view(['POST'])
def register_user(request):
    serializer = UserSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
```

### Login with JWT Tokens

```python
# accounts/views.py
@api_view(['POST'])
def login_user(request):
    serializer = LoginSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.validated_data["user"]
        refresh = RefreshToken.for_user(user)
        return Response({
            "message": "Login successful",
            "user_id": user.id,
            "username": user.username,
            "is_recruiter": user.is_recruiter,
            "is_jobseeker": user.is_jobseeker,
            "tokens": {
                "refresh": str(refresh),
                "access": str(refresh.access_token),
            }
        }, status=status.HTTP_200_OK)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
```

**Why JWT over sessions?**
- APIs are stateless
- Better for mobile apps
- No server-side session storage needed
- Tokens can be validated without database calls

---

## 🌐 API Endpoints

### URL Configuration

```python
# jobboard/urls.py (main URLs)
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('accounts.urls')),  # User endpoints
    path('api/', include('jobs.urls')),      # Job endpoints
]
```

### Jobs API

```python
# jobs/views.py
@api_view(['GET', 'POST'])
def job_list_create(request):
    if request.method == 'GET':
        # Public access - anyone can view jobs
        jobs = Job.objects.all()
        # ... filtering logic ...
        serializer = JobSerializer(jobs, many=True)
        return Response(serializer.data)

    elif request.method == 'POST':
        # Protected - only authenticated recruiters
        if not request.user.is_authenticated:
            return Response({"error": "Authentication required"}, status=401)
        if not request.user.is_recruiter:
            return Response({"error": "Only recruiters can post jobs"}, status=403)

        serializer = JobSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=201)
        return Response(serializer.errors, status=400)
```

**Why different permission levels?**
- **GET**: Public - anyone can browse jobs
- **POST**: Recruiters only - controlled job posting
- **PUT/PATCH/DELETE**: Owner only - recruiters can only modify their own jobs

---

## 🔒 Permissions & Security

### Authentication Classes

```python
# settings.py
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
}
```

### Manual Permission Checks

```python
# In views.py
if not request.user.is_authenticated:
    return Response({"error": "Authentication required"}, status=401)

if not request.user.is_recruiter:
    return Response({"error": "Only recruiters can post jobs"}, status=403)

# Check ownership
if job.recruiter and job.recruiter != request.user:
    return Response({"error": "You can only modify your own jobs"}, status=403)
```

**Why manual checks instead of decorators?**
- More control over error messages
- Can check multiple conditions
- Easier to debug and customize

---

## 🧪 Testing the API

### 1. Register a Recruiter

```bash
curl -X POST http://localhost:8000/api/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "recruiter1",
    "email": "recruiter1@example.com",
    "password": "securepass123",
    "is_recruiter": true
  }'
```

### 2. Login to Get Tokens

```bash
curl -X POST http://localhost:8000/api/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "recruiter1",
    "password": "securepass123"
  }'
```

**Response:**
```json
{
  "message": "Login successful",
  "tokens": {
    "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
  }
}
```

### 3. Create a Job Post

```bash
curl -X POST http://localhost:8000/api/jobs/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Senior Python Developer",
    "description": "Looking for experienced Python developer",
    "company": "Tech Corp",
    "location": "New York",
    "is_remote": true,
    "salary": 120000
  }'
```

### 4. Search Jobs (Public)

```bash
# Search for remote Python jobs
curl "http://localhost:8000/api/jobs/?search=python&is_remote=true"

# Filter by salary
curl "http://localhost:8000/api/jobs/?min_salary=100000"
```

---

## 📚 Common Django Patterns

### 1. Model Relationships

```python
# One-to-Many: One user can post many jobs
recruiter = models.ForeignKey(User, on_delete=models.CASCADE, related_name='jobs')

# Access: user.jobs.all() - get all jobs by this user
# Access: job.recruiter - get the user who posted this job
```

### 2. Query Filtering

```python
# Basic filtering
Job.objects.filter(is_remote=True)

# Complex queries with Q objects
from django.db.models import Q
Job.objects.filter(
    Q(title__icontains=keyword) | Q(description__icontains=keyword)
)

# Chaining filters
jobs = Job.objects.all()
if location:
    jobs = jobs.filter(location__icontains=location)
```

### 3. Serializer Validation

```python
class JobSerializer(serializers.ModelSerializer):
    def validate_title(self, value):
        if len(value) < 3:
            raise serializers.ValidationError("Title too short")
        return value
```

### 4. Context in Serializers

```python
# Pass request context to serializer
serializer = JobSerializer(data=request.data, context={'request': request})

# Access in serializer
def create(self, validated_data):
    user = self.context['request'].user
    validated_data['recruiter'] = user
    return super().create(validated_data)
```

---

## ✅ Best Practices Implemented

### 1. **Security**
- JWT authentication instead of sessions
- Password validation
- Permission checks on all protected endpoints
- Owner-only modifications

### 2. **API Design**
- RESTful endpoints
- Proper HTTP status codes
- Consistent error responses
- Clear URL structure

### 3. **Database Design**
- Proper foreign key relationships
- Nullable fields for flexibility
- Auto timestamps
- Descriptive field names

### 4. **Code Organization**
- Separate apps for different concerns
- Clear separation of models, views, serializers
- Reusable components

### 5. **User Experience**
- Comprehensive job search
- Clear error messages
- Token-based auth for easy API usage

---

## 🚀 Next Steps & Improvements

### Features to Add:
1. **Job Applications** - Allow job seekers to apply
2. **User Profiles** - Extended user information
3. **Email Notifications** - Job alerts, application updates
4. **File Uploads** - Resume uploads, company logos
5. **Admin Dashboard** - Django admin customization
6. **Pagination** - For large job lists
7. **Caching** - Redis for performance
8. **Testing** - Unit and integration tests

### Advanced Topics:
1. **Signals** - Automatic notifications
2. **Celery** - Background tasks
3. **Docker** - Containerization
4. **API Documentation** - Swagger/OpenAPI
5. **Rate Limiting** - Prevent API abuse
6. **Logging** - Better error tracking

---

## 📖 Learning Resources

1. **Official Django Documentation**: https://docs.djangoproject.com/
2. **Django REST Framework**: https://www.django-rest-framework.org/
3. **JWT Authentication**: https://django-rest-framework-simplejwt.readthedocs.io/
4. **Django Best Practices**: https://django-best-practices.readthedocs.io/

---

## 🎯 Key Takeaways

1. **Start Small**: Begin with basic models and views
2. **Security First**: Always implement authentication and permissions
3. **RESTful Design**: Follow REST principles for clean APIs
4. **Database Relations**: Use foreign keys for data relationships
5. **Validation**: Always validate data on both client and server
6. **Error Handling**: Provide clear, helpful error messages
7. **Testing**: Test your APIs thoroughly
8. **Documentation**: Keep your code well-documented

This project demonstrates real-world Django development with modern authentication, proper permissions, and clean API design. Each component was chosen for specific reasons related to security, scalability, and maintainability.

Happy coding! 🚀
