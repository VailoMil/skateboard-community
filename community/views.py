from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import sdexam, ExamRegistration
from django.contrib.auth.forms import UserCreationForm
from django.urls import reverse_lazy
from django.views.generic import CreateView

class RegisterView(CreateView):
    form_class = UserCreationForm
    success_url = reverse_lazy('login')
    template_name = 'community/register.html'

def home(request):
    exams = sdexam.objects.filter(is_public=True)
    context = {
        'exams': exams,
        'fio': 'Назаров Тимур',
        'group': '231-321'
    }
    return render(request, 'community/home.html', context)

def sdexam_view(request):
    exams = sdexam.objects.filter(is_public=True)
    user_registrations = []
    
    if request.user.is_authenticated:
        user_registrations = ExamRegistration.objects.filter(user=request.user).values_list('exam_id', flat=True)
    
    context = {
        'exams': exams,
        'fio': 'Назаров Тимур',
        'group': '231-321',
        'user_registrations': user_registrations
    }
    return render(request, 'community/sdexam.html', context)

@login_required
def register_for_exam(request, exam_id):
    exam = get_object_or_404(sdexam, id=exam_id, is_public=True)
    
    # Проверяем, не записан ли уже пользователь
    if ExamRegistration.objects.filter(user=request.user, exam=exam).exists():
        messages.warning(request, 'Вы уже записаны на этот экзамен!')
    else:
        ExamRegistration.objects.create(user=request.user, exam=exam)
        messages.success(request, f'Вы успешно записались на экзамен "{exam.name}"!')
    
    return redirect('sdexam')

@login_required
def unregister_from_exam(request, exam_id):
    exam = get_object_or_404(sdexam, id=exam_id)
    
    registration = ExamRegistration.objects.filter(user=request.user, exam=exam)
    if registration.exists():
        registration.delete()
        messages.success(request, f'Вы отменили запись на экзамен "{exam.name}"!')
    
    return redirect('sdexam')