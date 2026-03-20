from django.shortcuts import render
from rest_framework import viewsets, filters, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Task
from .serializers import TaskSerializer, RegisterSerializer


# ── Page Views ────────────────────────────────────────────────

def frontend(request):
    return render(request, 'tasks/index.html')

def login_page(request):
    return render(request, 'tasks/login.html')

def signup_page(request):
    return render(request, 'tasks/signup.html')


# ── Register API ──────────────────────────────────────────────

@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    """
    POST /api/auth/register/
    Create a new user and return JWT tokens immediately.
    """
    serializer = RegisterSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        # Generate JWT tokens for new user
        refresh = RefreshToken.for_user(user)
        return Response({
            "message": f"Welcome, {user.username}! Account created successfully.",
            "username": user.username,
            "email":    user.email,
            "access":   str(refresh.access_token),
            "refresh":  str(refresh),
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ── Task ViewSet ──────────────────────────────────────────────

class TaskViewSet(viewsets.ModelViewSet):
    """
    Full CRUD for tasks — each user sees ONLY their own tasks.
    """
    serializer_class   = TaskSerializer
    permission_classes = [IsAuthenticated]
    filter_backends    = [filters.SearchFilter, filters.OrderingFilter]
    search_fields      = ['title', 'description']
    ordering_fields    = ['created_at', 'due_date', 'priority']

    def get_queryset(self):
        # 👇 KEY: Only return tasks belonging to the logged-in user
        return Task.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        # 👇 Auto-assign logged-in user when creating a task
        serializer.save(user=self.request.user)

    @action(detail=False, methods=['get'], url_path='completed')
    def completed(self, request):
        tasks = self.get_queryset().filter(status='completed')
        serializer = self.get_serializer(tasks, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'], url_path='pending')
    def pending(self, request):
        tasks = self.get_queryset().filter(status='pending')
        serializer = self.get_serializer(tasks, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['patch'], url_path='mark-complete')
    def mark_complete(self, request, pk=None):
        task = self.get_object()
        task.status = 'completed'
        task.save()
        serializer = self.get_serializer(task)
        return Response({'message': 'Task marked as completed!', 'task': serializer.data})
