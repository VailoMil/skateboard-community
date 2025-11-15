from django.contrib import admin
from .models import sdexam, ExamRegistration

@admin.register(sdexam)
class sdexamAdmin(admin.ModelAdmin):
    list_display = ['name', 'created_date', 'exam_date', 'is_public']
    list_filter = ['is_public', 'created_date']
    search_fields = ['name', 'users__email']
    filter_horizontal = ['users']
    date_hierarchy = 'exam_date'

@admin.register(ExamRegistration)
class ExamRegistrationAdmin(admin.ModelAdmin):
    list_display = ['user', 'exam', 'registration_date']
    list_filter = ['registration_date', 'exam']
    search_fields = ['user__username', 'exam__name']