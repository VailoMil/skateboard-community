from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('sdexam/', views.sdexam_view, name='sdexam'),
    path('register/', views.RegisterView.as_view(), name='register'),
    path('exam/register/<int:exam_id>/', views.register_for_exam, name='register_exam'),
    path('exam/unregister/<int:exam_id>/', views.unregister_from_exam, name='unregister_exam'),
]