from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.core.files.storage import default_storage
from django.conf import settings
import json
import os
from .models import Surah, Recitation, RecitationError, UserProfile, QuranText, TeacherFeedback
from .utils.audio_processor import AudioProcessor
from .utils.text_analyzer import TextAnalyzer
import logging

logger = logging.getLogger(__name__)

def home(request):
    """الصفحة الرئيسية"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'recitations/home.html')

def user_login(request):
    """تسجيل الدخول"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, 'تم تسجيل الدخول بنجاح')
            return redirect('dashboard')
        else:
            messages.error(request, 'اسم المستخدم أو كلمة المرور غير صحيحة')
    
    return render(request, 'recitations/login.html')

def user_logout(request):
    """تسجيل الخروج"""
    logout(request)
    messages.success(request, 'تم تسجيل الخروج بنجاح')
    return redirect('home')

@login_required
def dashboard(request):
    """لوحة التحكم"""
    user_profile = UserProfile.objects.filter(user=request.user).first()
    recent_recitations = Recitation.objects.filter(user=request.user).order_by('-created_at')[:5]
    
    context = {
        'user_profile': user_profile,
        'recent_recitations': recent_recitations,
        'total_recitations': Recitation.objects.filter(user=request.user).count(),
    }
    
    return render(request, 'recitations/dashboard.html', context)

@login_required
def new_recitation(request):
    """صفحة تسجيل تلاوة جديدة"""
    surahs = Surah.objects.all().order_by('number')
    qiraat_choices = QuranText.QIRAAT_CHOICES
    
    context = {
        'surahs': surahs,
        'qiraat_choices': qiraat_choices,
    }
    
    return render(request, 'recitations/new_recitation.html', context)

@csrf_exempt
@login_required
def upload_recitation(request):
    """رفع ملف التلاوة ومعالجته"""
    if request.method == 'POST':
        try:
            # استلام البيانات
            surah_id = request.POST.get('surah')
            ayah_start = int(request.POST.get('ayah_start'))
            ayah_end = int(request.POST.get('ayah_end'))
            qiraat = request.POST.get('qiraat', 'hafs')
            audio_file = request.FILES.get('audio_file')
            
            if not audio_file:
                return JsonResponse({'error': 'لم يتم رفع ملف صوتي'}, status=400)
            
            # التحقق من صحة البيانات
            surah = get_object_or_404(Surah, id=surah_id)
            
            if ayah_start > ayah_end or ayah_start < 1 or ayah_end > surah.total_ayahs:
                return JsonResponse({'error': 'نطاق الآيات غير صحيح'}, status=400)
            
            # إنشاء سجل التلاوة
            recitation = Recitation.objects.create(
                user=request.user,
                surah=surah,
                ayah_start=ayah_start,
                ayah_end=ayah_end,
                qiraat=qiraat,
                audio_file=audio_file,
                status='processing'
            )
            
            # معالجة الصوت في الخلفية
            process_recitation_async(recitation.id)
            
            return JsonResponse({
                'success': True,
                'recitation_id': recitation.id,
                'message': 'تم رفع التلاوة بنجاح وبدأت المعالجة'
            })
            
        except Exception as e:
            logger.error(f"خطأ في رفع التلاوة: {str(e)}")
            return JsonResponse({'error': 'حدث خطأ في رفع التلاوة'}, status=500)
    
    return JsonResponse({'error': 'طريقة غير مدعومة'}, status=405)

def process_recitation_async(recitation_id):
    """معالجة التلاوة (يجب تشغيلها في مهمة خلفية في الإنتاج)"""
    try:
        recitation = Recitation.objects.get(id=recitation_id)
        
        # تحديث الحالة
        recitation.status = 'processing'
        recitation.save()
        
        # معالجة الصوت
        audio_processor = AudioProcessor()
        text_analyzer = TextAnalyzer()
        
        # تحويل الصوت إلى نص
        audio_file_path = recitation.audio_file.path
        transcribed_text = audio_processor.transcribe_audio(audio_file_path)
        
        # الحصول على النص المرجعي
        reference_text = text_analyzer.get_reference_text(
            recitation.surah,
            recitation.ayah_start,
            recitation.ayah_end,
            recitation.qiraat
        )
        
        # مقارنة النصوص
        comparison_result = text_analyzer.compare_texts(transcribed_text, reference_text)
        
        # حفظ النتائج
        recitation.transcript = transcribed_text
        recitation.accuracy_score = comparison_result['accuracy_score']
        recitation.status = 'completed'
        recitation.save()
        
        # حفظ الأخطاء
        for i, error in enumerate(comparison_result['errors']):
            RecitationError.objects.create(
                recitation=recitation,
                ayah_number=recitation.ayah_start,  # تبسيط - يجب تحديد الآية الدقيقة
                word_position=error['position'],
                error_type=error['type'],
                severity=error['severity'],
                expected_text=error['expected'],
                actual_text=error['actual'],
                confidence_score=0.8  # قيمة افتراضية
            )
        
        logger.info(f"تم معالجة التلاوة {recitation_id} بنجاح")
        
    except Exception as e:
        logger.error(f"خطأ في معالجة التلاوة {recitation_id}: {str(e)}")
        try:
            recitation = Recitation.objects.get(id=recitation_id)
            recitation.status = 'failed'
            recitation.save()
        except:
            pass

@login_required
def recitation_detail(request, recitation_id):
    """تفاصيل التلاوة"""
    recitation = get_object_or_404(Recitation, id=recitation_id, user=request.user)
    errors = RecitationError.objects.filter(recitation=recitation).order_by('ayah_number', 'word_position')
    teacher_feedback = TeacherFeedback.objects.filter(recitation=recitation).order_by('-created_at')
    
    # تجميع الأخطاء حسب النوع
    errors_by_type = {}
    for error in errors:
        error_type = error.get_error_type_display()
        if error_type not in errors_by_type:
            errors_by_type[error_type] = 0
        errors_by_type[error_type] += 1
    
    context = {
        'recitation': recitation,
        'errors': errors,
        'errors_by_type': errors_by_type,
        'teacher_feedback': teacher_feedback,
    }
    
    return render(request, 'recitations/recitation_detail.html', context)

@login_required
def recitation_status(request, recitation_id):
    """التحقق من حالة معالجة التلاوة"""
    recitation = get_object_or_404(Recitation, id=recitation_id, user=request.user)
    
    return JsonResponse({
        'status': recitation.status,
        'accuracy_score': recitation.accuracy_score,
        'transcript': recitation.transcript,
    })

@login_required
def my_recitations(request):
    """قائمة تلاوات المستخدم"""
    recitations = Recitation.objects.filter(user=request.user).order_by('-created_at')
    
    context = {
        'recitations': recitations,
    }
    
    return render(request, 'recitations/my_recitations.html', context)

@login_required
def get_surah_info(request, surah_id):
    """الحصول على معلومات السورة"""
    surah = get_object_or_404(Surah, id=surah_id)
    
    return JsonResponse({
        'name_arabic': surah.name_arabic,
        'name_english': surah.name_english,
        'total_ayahs': surah.total_ayahs,
        'revelation_type': surah.get_revelation_type_display(),
    })

# Views للمعلمين والمديرين
@login_required
def teacher_dashboard(request):
    """لوحة تحكم المعلم"""
    user_profile = UserProfile.objects.filter(user=request.user).first()
    
    if not user_profile or user_profile.role not in ['teacher', 'admin']:
        messages.error(request, 'ليس لديك صلاحية للوصول لهذه الصفحة')
        return redirect('dashboard')
    
    # إحصائيات المعلم
    all_recitations = Recitation.objects.filter(status='completed').order_by('-created_at')
    pending_feedback = all_recitations.filter(teacher_feedback__isnull=True)
    
    context = {
        'all_recitations': all_recitations[:10],
        'pending_feedback': pending_feedback[:5],
        'total_students': UserProfile.objects.filter(role='student').count(),
    }
    
    return render(request, 'recitations/teacher_dashboard.html', context)

@login_required
def add_teacher_feedback(request, recitation_id):
    """إضافة ملاحظات المعلم"""
    user_profile = UserProfile.objects.filter(user=request.user).first()
    
    if not user_profile or user_profile.role not in ['teacher', 'admin']:
        messages.error(request, 'ليس لديك صلاحية لإضافة ملاحظات')
        return redirect('dashboard')
    
    recitation = get_object_or_404(Recitation, id=recitation_id)
    
    if request.method == 'POST':
        feedback_text = request.POST.get('feedback')
        rating = int(request.POST.get('rating'))
        
        TeacherFeedback.objects.create(
            recitation=recitation,
            teacher=request.user,
            feedback=feedback_text,
            rating=rating
        )
        
        messages.success(request, 'تم إضافة الملاحظات بنجاح')
        return redirect('teacher_dashboard')
    
    context = {
        'recitation': recitation,
    }
    
    return render(request, 'recitations/add_feedback.html', context)

