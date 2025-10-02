from django.urls import path 
from . import views
from rest_framework_simplejwt.views import TokenRefreshView

urlpatterns = [
    path('api/register/', views.register_user, name='register-user'),
    path('api/login/', views.login_user, name='login-user'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token-refresh'),
]