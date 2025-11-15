from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import sdexam, ExamRegistration
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.urls import reverse_lazy
from django.views.generic import CreateView
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django import forms

# Кастомная форма регистрации с email
class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        label='Email',
        help_text='Обязательное поле. На этот email будут приходить уведомления.'
    )
    
    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('Пользователь с таким email уже существует.')
        return email
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user

class RegisterView(CreateView):
    form_class = CustomUserCreationForm  # Используем кастомную форму с email
    success_url = reverse_lazy('login')
    template_name = 'community/register.html'

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Регистрация прошла успешно! Теперь вы можете войти в систему.')
        return response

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

def send_exam_registration_email(user, exam):
    # Проверяем, есть ли email у пользователя
    if not user.email:
        return False
        
    subject = f'Вы успешно записались на экзамен: {exam.name}'
    
    # HTML версия письма
    html_message = render_to_string('community/email/exam_registration.html', {
        'user': user,
        'exam': exam,
    })
    
    # Текстовая версия письма
    plain_message = strip_tags(html_message)
    
    try:
        send_mail(
            subject=subject,
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            html_message=html_message,
        )
        return True
    except Exception as e:
        print(f"Ошибка отправки email: {e}")
        return False

def send_exam_cancellation_email(user, exam):
    # Проверяем, есть ли email у пользователя
    if not user.email:
        return False
        
    subject = f'Вы отменили запись на экзамен: {exam.name}'
    
    html_message = render_to_string('community/email/exam_cancellation.html', {
        'user': user,
        'exam': exam,
    })
    
    plain_message = strip_tags(html_message)
    
    try:
        send_mail(
            subject=subject,
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            html_message=html_message,
        )
        return True
    except Exception as e:
        print(f"Ошибка отправки email: {e}")
        return False

@login_required
def register_for_exam(request, exam_id):
    exam = get_object_or_404(sdexam, id=exam_id, is_public=True)
    
    # Проверяем, не записан ли уже пользователь
    if ExamRegistration.objects.filter(user=request.user, exam=exam).exists():
        messages.warning(request, 'Вы уже записаны на этот экзамен!')
    else:
        # Создаем запись в ExamRegistration
        ExamRegistration.objects.create(user=request.user, exam=exam)
        # И добавляем пользователя в M2M поле экзамена
        exam.users.add(request.user)
        messages.success(request, f'Вы успешно записались на экзамен "{exam.name}"!')
        
        # Отправка email уведомления
        if send_exam_registration_email(request.user, exam):
            messages.info(request, 'На вашу почту отправлено подтверждение!')
        else:
            messages.warning(request, 'Не удалось отправить email подтверждение. Проверьте ваш email в профиле.')
    
    return redirect('sdexam')

@login_required
def unregister_from_exam(request, exam_id):
    exam = get_object_or_404(sdexam, id=exam_id)
    
    registration = ExamRegistration.objects.filter(user=request.user, exam=exam)
    if registration.exists():
        registration.delete()
        # Убираем пользователя из M2M поля
        exam.users.remove(request.user)
        messages.success(request, f'Вы отменили запись на экзамен "{exam.name}"!')
        
        # Отправка email уведомления об отмене
        if send_exam_cancellation_email(request.user, exam):
            messages.info(request, 'На вашу почту отправлено уведомление об отмене!')
        else:
            messages.warning(request, 'Не удалось отправить email уведомление. Проверьте ваш email в профиле.')
    
    return redirect('sdexam')