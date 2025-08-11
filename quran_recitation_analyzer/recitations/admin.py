from django.contrib import admin
from .models import UserProfile, Surah, QuranText, Recitation, RecitationError, ModelSettings, TeacherFeedback

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'role', 'phone', 'created_at']
    list_filter = ['role', 'created_at']
    search_fields = ['user__username', 'user__first_name', 'user__last_name', 'phone']

@admin.register(Surah)
class SurahAdmin(admin.ModelAdmin):
    list_display = ['number', 'name_arabic', 'name_english', 'total_ayahs', 'revelation_type']
    list_filter = ['revelation_type']
    search_fields = ['name_arabic', 'name_english']
    ordering = ['number']

@admin.register(QuranText)
class QuranTextAdmin(admin.ModelAdmin):
    list_display = ['surah', 'ayah_number', 'qiraat', 'text']
    list_filter = ['qiraat', 'surah']
    search_fields = ['text', 'surah__name_arabic']
    ordering = ['surah__number', 'ayah_number']

@admin.register(Recitation)
class RecitationAdmin(admin.ModelAdmin):
    list_display = ['user', 'surah', 'ayah_start', 'ayah_end', 'qiraat', 'status', 'accuracy_score', 'created_at']
    list_filter = ['status', 'qiraat', 'created_at', 'surah']
    search_fields = ['user__username', 'surah__name_arabic']
    readonly_fields = ['created_at', 'processed_at']
    ordering = ['-created_at']

@admin.register(RecitationError)
class RecitationErrorAdmin(admin.ModelAdmin):
    list_display = ['recitation', 'ayah_number', 'word_position', 'error_type', 'severity', 'expected_text', 'actual_text']
    list_filter = ['error_type', 'severity']
    search_fields = ['expected_text', 'actual_text', 'recitation__user__username']
    ordering = ['recitation', 'ayah_number', 'word_position']

@admin.register(ModelSettings)
class ModelSettingsAdmin(admin.ModelAdmin):
    list_display = ['current_model', 'confidence_threshold', 'is_active', 'updated_at']
    list_filter = ['is_active', 'updated_at']

@admin.register(TeacherFeedback)
class TeacherFeedbackAdmin(admin.ModelAdmin):
    list_display = ['recitation', 'teacher', 'rating', 'created_at']
    list_filter = ['rating', 'created_at']
    search_fields = ['teacher__username', 'recitation__user__username', 'feedback']
    ordering = ['-created_at']

