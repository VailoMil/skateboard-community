from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('sdexam/', views.sdexam_view, name='sdexam'),
    path('register/', views.RegisterView.as_view(), name='register'),
    path('exam/register/<int:exam_id>/', views.register_for_exam, name='register_exam'),
    path('exam/unregister/<int:exam_id>/', views.unregister_from_exam, name='unregister_exam'),
    # Добавляем URLs для аутентификации
    path('login/', auth_views.LoginView.as_view(template_name='community/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='/'), name='logout')
]