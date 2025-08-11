from django.urls import path
from . import views

urlpatterns = [
    # الصفحات الرئيسية
    path('', views.home, name='home'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # التلاوات
    path('new-recitation/', views.new_recitation, name='new_recitation'),
    path('upload-recitation/', views.upload_recitation, name='upload_recitation'),
    path('recitation/<int:recitation_id>/', views.recitation_detail, name='recitation_detail'),
    path('recitation/<int:recitation_id>/status/', views.recitation_status, name='recitation_status'),
    path('my-recitations/', views.my_recitations, name='my_recitations'),
    
    # API endpoints
    path('api/surah/<int:surah_id>/', views.get_surah_info, name='get_surah_info'),
    
    # صفحات المعلمين
    path('teacher/', views.teacher_dashboard, name='teacher_dashboard'),
    path('teacher/feedback/<int:recitation_id>/', views.add_teacher_feedback, name='add_teacher_feedback'),
]

