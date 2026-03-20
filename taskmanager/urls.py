from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse
from django.shortcuts import redirect   
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from tasks.views import frontend, login_page, signup_page

def home(request):
   return redirect('/login/')  

urlpatterns = [
    # Pages
    path('',          home),
    path('frontend/', frontend,     name='frontend'),
    path('login/',    login_page,   name='login'),
    path('signup/',   signup_page,  name='signup'),

    # Admin
    path('admin/', admin.site.urls),

    # API
    path('api/', include('tasks.urls')),

    # JWT Auth endpoints
    path('api/auth/login/',   TokenObtainPairView.as_view(),  name='token_obtain'),
    path('api/auth/refresh/', TokenRefreshView.as_view(),     name='token_refresh'),
]
