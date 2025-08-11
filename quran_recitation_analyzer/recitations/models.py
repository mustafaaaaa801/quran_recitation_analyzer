from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class UserProfile(models.Model):
    """ملف تعريف المستخدم الموسع"""
    ROLE_CHOICES = [
        ('student', 'طالب'),
        ('teacher', 'معلم'),
        ('admin', 'مدير'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name='المستخدم')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='student', verbose_name='الدور')
    phone = models.CharField(max_length=15, blank=True, null=True, verbose_name='رقم الهاتف')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاريخ الإنشاء')
    
    class Meta:
        verbose_name = 'ملف تعريف المستخدم'
        verbose_name_plural = 'ملفات تعريف المستخدمين'
    
    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"

class Surah(models.Model):
    """نموذج السورة"""
    number = models.IntegerField(unique=True, verbose_name='رقم السورة')
    name_arabic = models.CharField(max_length=100, verbose_name='اسم السورة بالعربية')
    name_english = models.CharField(max_length=100, verbose_name='اسم السورة بالإنجليزية')
    total_ayahs = models.IntegerField(verbose_name='عدد الآيات')
    revelation_type = models.CharField(max_length=10, choices=[('meccan', 'مكية'), ('medinan', 'مدنية')], verbose_name='نوع النزول')
    
    class Meta:
        verbose_name = 'سورة'
        verbose_name_plural = 'السور'
        ordering = ['number']
    
    def __str__(self):
        return f"{self.number}. {self.name_arabic}"

class QuranText(models.Model):
    """نص القرآن الكريم حسب القراءات المختلفة"""
    QIRAAT_CHOICES = [
        ('hafs', 'حفص عن عاصم'),
        ('warsh', 'ورش عن نافع'),
        ('qaloon', 'قالون عن نافع'),
        ('douri', 'الدوري عن أبي عمرو'),
    ]
    
    surah = models.ForeignKey(Surah, on_delete=models.CASCADE, verbose_name='السورة')
    ayah_number = models.IntegerField(verbose_name='رقم الآية')
    qiraat = models.CharField(max_length=10, choices=QIRAAT_CHOICES, default='hafs', verbose_name='القراءة')
    text = models.TextField(verbose_name='نص الآية')
    
    class Meta:
        verbose_name = 'نص قرآني'
        verbose_name_plural = 'النصوص القرآنية'
        unique_together = ['surah', 'ayah_number', 'qiraat']
        ordering = ['surah__number', 'ayah_number']
    
    def __str__(self):
        return f"{self.surah.name_arabic} - آية {self.ayah_number} ({self.get_qiraat_display()})"

class Recitation(models.Model):
    """تسجيل التلاوة"""
    STATUS_CHOICES = [
        ('pending', 'في الانتظار'),
        ('processing', 'قيد المعالجة'),
        ('completed', 'مكتمل'),
        ('failed', 'فشل'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='المستخدم')
    surah = models.ForeignKey(Surah, on_delete=models.CASCADE, verbose_name='السورة')
    ayah_start = models.IntegerField(verbose_name='الآية الأولى')
    ayah_end = models.IntegerField(verbose_name='الآية الأخيرة')
    qiraat = models.CharField(max_length=10, choices=QuranText.QIRAAT_CHOICES, default='hafs', verbose_name='القراءة')
    audio_file = models.FileField(upload_to='recitations/', verbose_name='ملف الصوت')
    transcript = models.TextField(blank=True, null=True, verbose_name='النص المستخرج')
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='pending', verbose_name='الحالة')
    accuracy_score = models.FloatField(blank=True, null=True, verbose_name='درجة الدقة')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاريخ الإنشاء')
    processed_at = models.DateTimeField(blank=True, null=True, verbose_name='تاريخ المعالجة')
    
    class Meta:
        verbose_name = 'تلاوة'
        verbose_name_plural = 'التلاوات'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.surah.name_arabic} ({self.ayah_start}-{self.ayah_end})"
    
    def save(self, *args, **kwargs):
        if self.status == 'completed' and not self.processed_at:
            self.processed_at = timezone.now()
        super().save(*args, **kwargs)

class RecitationError(models.Model):
    """أخطاء التلاوة"""
    ERROR_TYPES = [
        ('pronunciation', 'خطأ في النطق'),
        ('tajweed', 'خطأ في التجويد'),
        ('memorization', 'خطأ في الحفظ'),
        ('omission', 'حذف'),
        ('addition', 'إضافة'),
        ('substitution', 'استبدال'),
    ]
    
    SEVERITY_CHOICES = [
        ('low', 'منخفض'),
        ('medium', 'متوسط'),
        ('high', 'عالي'),
    ]
    
    recitation = models.ForeignKey(Recitation, on_delete=models.CASCADE, related_name='errors', verbose_name='التلاوة')
    ayah_number = models.IntegerField(verbose_name='رقم الآية')
    word_position = models.IntegerField(verbose_name='موضع الكلمة')
    error_type = models.CharField(max_length=15, choices=ERROR_TYPES, verbose_name='نوع الخطأ')
    severity = models.CharField(max_length=10, choices=SEVERITY_CHOICES, default='medium', verbose_name='درجة الخطورة')
    expected_text = models.CharField(max_length=200, verbose_name='النص المتوقع')
    actual_text = models.CharField(max_length=200, blank=True, null=True, verbose_name='النص الفعلي')
    comment = models.TextField(blank=True, null=True, verbose_name='تعليق')
    confidence_score = models.FloatField(default=0.0, verbose_name='درجة الثقة')
    
    class Meta:
        verbose_name = 'خطأ في التلاوة'
        verbose_name_plural = 'أخطاء التلاوة'
        ordering = ['ayah_number', 'word_position']
    
    def __str__(self):
        return f"{self.recitation} - آية {self.ayah_number} - {self.get_error_type_display()}"

class ModelSettings(models.Model):
    """إعدادات النماذج والنظام"""
    current_model = models.CharField(max_length=200, default='wav2vec2-base-arabic', verbose_name='النموذج الحالي')
    model_path = models.CharField(max_length=500, verbose_name='مسار النموذج')
    supported_qiraat = models.JSONField(default=list, verbose_name='القراءات المدعومة')
    confidence_threshold = models.FloatField(default=0.7, verbose_name='حد الثقة')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاريخ التحديث')
    is_active = models.BooleanField(default=True, verbose_name='نشط')
    
    class Meta:
        verbose_name = 'إعدادات النموذج'
        verbose_name_plural = 'إعدادات النماذج'
    
    def __str__(self):
        return f"إعدادات النموذج - {self.current_model}"

class TeacherFeedback(models.Model):
    """ملاحظات المعلم"""
    recitation = models.ForeignKey(Recitation, on_delete=models.CASCADE, related_name='teacher_feedback', verbose_name='التلاوة')
    teacher = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='المعلم')
    feedback = models.TextField(verbose_name='الملاحظات')
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)], verbose_name='التقييم')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاريخ الإنشاء')
    
    class Meta:
        verbose_name = 'ملاحظات المعلم'
        verbose_name_plural = 'ملاحظات المعلمين'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"ملاحظات {self.teacher.username} على {self.recitation}"

