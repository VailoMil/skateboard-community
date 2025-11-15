from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class sdexam(models.Model):
    name = models.CharField(max_length=200, verbose_name="Название экзамена")
    created_date = models.DateTimeField(default=timezone.now, verbose_name="Дата создания записи")
    exam_date = models.DateTimeField(verbose_name="Дата проведения экзамена")
    image = models.ImageField(upload_to='exam_images/', blank=True, null=True, verbose_name="Изображение задания")
    users = models.ManyToManyField(User, verbose_name="Пользователи")
    is_public = models.BooleanField(default=False, verbose_name="Опубликовано")
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name = "Экзамен"
        verbose_name_plural = "Экзамены"

class ExamRegistration(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Пользователь")
    exam = models.ForeignKey(sdexam, on_delete=models.CASCADE, verbose_name="Экзамен")
    registration_date = models.DateTimeField(auto_now_add=True, verbose_name="Дата регистрации")
    
    class Meta:
        verbose_name = "Регистрация на экзамен"
        verbose_name_plural = "Регистрации на экзамены"
        unique_together = ['user', 'exam']  # Один пользователь может записаться на экзамен только один раз