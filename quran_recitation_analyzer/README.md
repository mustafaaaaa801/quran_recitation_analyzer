# تطبيق تحليل تلاوة القرآن الكريم

## نظرة عامة

تطبيق ذكي لتحليل وتقييم تلاوة القرآن الكريم باستخدام تقنيات الذكاء الاصطناعي. يستخدم نموذج Wav2Vec2 لتحويل الصوت إلى نص ومقارنته مع النص المرجعي لاكتشاف الأخطاء وتصنيفها.

## المميزات

- 🎯 **تحليل ذكي للتلاوة** باستخدام Wav2Vec2
- 📖 **دعم قراءات متعددة** (حفص، ورش، قالون، الدوري)
- 🔍 **كشف وتصنيف الأخطاء** (نطق، حفظ، تجويد)
- 👥 **نظام أدوار** للطلاب والمعلمين
- 📊 **تقارير مفصلة** وإحصائيات
- 🌐 **واجهة عربية** متجاوبة
- 🔒 **عمل محلي** بدون اتصال إنترنت

## متطلبات النظام

### الأجهزة
- معالج: Intel Core i5 أو AMD Ryzen 5 (4 أنوية على الأقل)
- ذاكرة: 16 جيجابايت RAM (8 جيجابايت كحد أدنى)
- تخزين: 100 جيجابايت مساحة حرة
- شبكة: 100 ميجابت/ثانية

### البرمجيات
- نظام التشغيل: Ubuntu 20.04+ / CentOS 8+ / Windows Server 2019+
- Python 3.8+
- MySQL 8.0+ أو MariaDB 10.5+
- متصفح ويب حديث

## التثبيت السريع

### 1. إعداد البيئة

```bash
# تثبيت Python 3.11
sudo apt update
sudo apt install python3.11 python3.11-venv python3.11-dev

# تثبيت MySQL
sudo apt install mysql-server
sudo mysql_secure_installation
```

### 2. إعداد قاعدة البيانات

```sql
CREATE DATABASE quran_recitation_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'quran_user'@'localhost' IDENTIFIED BY 'strong_password_here';
GRANT ALL PRIVILEGES ON quran_recitation_db.* TO 'quran_user'@'localhost';
FLUSH PRIVILEGES;
```

### 3. إعداد التطبيق

```bash
# إنشاء مجلد المشروع
mkdir /opt/quran_app
cd /opt/quran_app

# إنشاء البيئة الافتراضية
python3.11 -m venv venv
source venv/bin/activate

# نسخ ملفات التطبيق (استبدل بالمسار الصحيح)
cp -r /path/to/quran_recitation_analyzer/* .

# تثبيت التبعيات
pip install -r requirements.txt

# تطبيق الهجرات
python manage.py migrate

# تعبئة البيانات الأساسية
python manage.py populate_quran_data

# إنشاء مستخدم مدير
python manage.py createsuperuser
```

### 4. تشغيل التطبيق

```bash
# للاختبار (خادم التطوير)
python manage.py runserver 0.0.0.0:8000

# للإنتاج (مع Gunicorn)
pip install gunicorn
gunicorn quran_checker.wsgi:application --bind 0.0.0.0:8000
```

## الإعدادات

### ملف settings.py

```python
# إعدادات قاعدة البيانات
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'quran_recitation_db',
        'USER': 'quran_user',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '3306',
        'OPTIONS': {
            'charset': 'utf8mb4',
        },
    }
}

# إعدادات الأمان
ALLOWED_HOSTS = ['your-server-ip', 'localhost']
CSRF_TRUSTED_ORIGINS = ['http://your-server-ip:8000']
```

## الاستخدام

### للطلاب
1. تسجيل الدخول بالحساب المخصص
2. اختيار السورة والآيات المراد تلاوتها
3. تحديد القراءة المطلوبة
4. رفع الملف الصوتي للتلاوة
5. مراجعة النتائج والأخطاء المكتشفة

### للمعلمين
1. الوصول للوحة التحكم
2. مراجعة تلاوات الطلاب
3. إضافة ملاحظات وتوجيهات
4. متابعة تقدم الطلاب
5. إنشاء تقارير مفصلة

## هيكل المشروع

```
quran_recitation_analyzer/
├── quran_checker/          # إعدادات المشروع الرئيسية
├── recitations/            # تطبيق التلاوات
│   ├── models.py          # نماذج قاعدة البيانات
│   ├── views.py           # معالجات الطلبات
│   ├── utils/             # أدوات مساعدة
│   │   ├── audio_processor.py
│   │   └── text_analyzer.py
│   └── templates/         # قوالب HTML
├── voice_model/           # نماذج الذكاء الاصطناعي
├── static/               # ملفات CSS/JS/صور
├── media/                # ملفات مرفوعة
└── requirements.txt      # قائمة التبعيات
```

## الصيانة

### النسخ الاحتياطي

```bash
# نسخ احتياطي لقاعدة البيانات
mysqldump -u quran_user -p quran_recitation_db > backup_$(date +%Y%m%d).sql

# نسخ احتياطي للملفات المرفوعة
tar -czf media_backup_$(date +%Y%m%d).tar.gz media/
```

### مراقبة السجلات

```bash
# عرض سجلات Django
tail -f logs/django.log

# عرض سجلات النظام
journalctl -u quran-app -f
```

## استكشاف الأخطاء

### مشاكل شائعة

1. **خطأ اتصال قاعدة البيانات**
   - تحقق من إعدادات DATABASES في settings.py
   - تأكد من تشغيل خدمة MySQL
   - اختبر الاتصال: `mysql -u quran_user -p`

2. **خطأ في تحميل النموذج**
   - تحقق من وجود ملفات النموذج في voice_model/
   - تأكد من صلاحيات القراءة للملفات
   - راجع سجلات الأخطاء

3. **مشاكل رفع الملفات**
   - تحقق من صلاحيات مجلد media/
   - تأكد من إعدادات MEDIA_ROOT و MEDIA_URL
   - راجع حدود حجم الملف

## الأمان

- استخدم كلمات مرور قوية
- فعّل جدار الحماية
- حدّث النظام والتطبيق بانتظام
- راجع السجلات دورياً
- اعمل نسخ احتياطية منتظمة

## الدعم

للحصول على المساعدة:
1. راجع دليل النشر الشامل
2. تحقق من السجلات للأخطاء
3. ابحث في الوثائق الرسمية لـ Django
4. تواصل مع فريق الدعم الفني

## الترخيص

هذا المشروع مطور لأغراض تعليمية وخيرية لخدمة القرآن الكريم.

---

**تم التطوير بواسطة:** Manus AI  
**التاريخ:** يوليو 2024  
**الإصدار:** 1.0

