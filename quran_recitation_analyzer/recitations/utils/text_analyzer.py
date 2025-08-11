"""
محلل النصوص لمقارنة التلاوة مع النص الصحيح
يستخدم خوارزميات مقارنة النصوص لاكتشاف الأخطاء
"""

import difflib
from Levenshtein import distance, ratio
import re
from django.conf import settings
from ..models import QuranText, RecitationError
import logging

logger = logging.getLogger(__name__)

class TextAnalyzer:
    """محلل النصوص الرئيسي"""
    
    def __init__(self):
        self.arabic_diacritics = re.compile(r'[\u064B-\u065F\u0670\u0640]')
        self.arabic_punctuation = re.compile(r'[۔۰-۹٠-٩]')
    
    def normalize_arabic_text(self, text):
        """تطبيع النص العربي"""
        # إزالة التشكيل
        text = self.arabic_diacritics.sub('', text)
        
        # إزالة علامات الترقيم العربية
        text = self.arabic_punctuation.sub('', text)
        
        # توحيد الهمزات
        text = text.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا')
        text = text.replace('ة', 'ه')
        text = text.replace('ى', 'ي')
        
        # إزالة المسافات الزائدة
        text = ' '.join(text.split())
        
        return text.strip()
    
    def get_reference_text(self, surah, ayah_start, ayah_end, qiraat='hafs'):
        """الحصول على النص المرجعي للآيات"""
        try:
            reference_texts = []
            
            for ayah_num in range(ayah_start, ayah_end + 1):
                quran_text = QuranText.objects.filter(
                    surah=surah,
                    ayah_number=ayah_num,
                    qiraat=qiraat
                ).first()
                
                if quran_text:
                    reference_texts.append(quran_text.text)
                else:
                    logger.warning(f"لم يتم العثور على النص للآية {ayah_num} من سورة {surah.name_arabic}")
            
            return ' '.join(reference_texts)
            
        except Exception as e:
            logger.error(f"خطأ في الحصول على النص المرجعي: {str(e)}")
            raise
    
    def compare_texts(self, transcribed_text, reference_text):
        """مقارنة النص المستخرج مع النص المرجعي"""
        try:
            # تطبيع النصوص
            transcribed_normalized = self.normalize_arabic_text(transcribed_text)
            reference_normalized = self.normalize_arabic_text(reference_text)
            
            # تقسيم النصوص إلى كلمات
            transcribed_words = transcribed_normalized.split()
            reference_words = reference_normalized.split()
            
            # حساب نسبة التشابه
            similarity_ratio = ratio(transcribed_normalized, reference_normalized)
            
            # العثور على الاختلافات
            differences = list(difflib.unified_diff(
                reference_words,
                transcribed_words,
                lineterm='',
                n=0
            ))
            
            # تحليل الأخطاء
            errors = self.analyze_errors(transcribed_words, reference_words)
            
            return {
                'similarity_ratio': similarity_ratio,
                'accuracy_score': similarity_ratio * 100,
                'differences': differences,
                'errors': errors,
                'transcribed_words': transcribed_words,
                'reference_words': reference_words
            }
            
        except Exception as e:
            logger.error(f"خطأ في مقارنة النصوص: {str(e)}")
            raise
    
    def analyze_errors(self, transcribed_words, reference_words):
        """تحليل الأخطاء بالتفصيل"""
        errors = []
        
        try:
            # استخدام SequenceMatcher للعثور على الاختلافات
            matcher = difflib.SequenceMatcher(None, reference_words, transcribed_words)
            
            for tag, i1, i2, j1, j2 in matcher.get_opcodes():
                if tag == 'delete':
                    # كلمات محذوفة (حذف)
                    for i in range(i1, i2):
                        errors.append({
                            'type': 'omission',
                            'position': i,
                            'expected': reference_words[i],
                            'actual': '',
                            'severity': 'high'
                        })
                
                elif tag == 'insert':
                    # كلمات مضافة (إضافة)
                    for j in range(j1, j2):
                        errors.append({
                            'type': 'addition',
                            'position': i1,
                            'expected': '',
                            'actual': transcribed_words[j],
                            'severity': 'medium'
                        })
                
                elif tag == 'replace':
                    # كلمات مستبدلة (استبدال)
                    for i, j in zip(range(i1, i2), range(j1, j2)):
                        # تحديد نوع الخطأ بدقة أكبر
                        error_type = self.classify_error_type(
                            reference_words[i], 
                            transcribed_words[j] if j < len(transcribed_words) else ''
                        )
                        
                        errors.append({
                            'type': error_type,
                            'position': i,
                            'expected': reference_words[i],
                            'actual': transcribed_words[j] if j < len(transcribed_words) else '',
                            'severity': self.calculate_error_severity(reference_words[i], transcribed_words[j] if j < len(transcribed_words) else '')
                        })
            
            return errors
            
        except Exception as e:
            logger.error(f"خطأ في تحليل الأخطاء: {str(e)}")
            return []
    
    def classify_error_type(self, expected_word, actual_word):
        """تصنيف نوع الخطأ"""
        if not actual_word:
            return 'omission'
        
        if not expected_word:
            return 'addition'
        
        # حساب التشابه بين الكلمتين
        similarity = ratio(expected_word, actual_word)
        
        if similarity > 0.7:
            return 'pronunciation'  # خطأ في النطق
        elif similarity > 0.4:
            return 'memorization'   # خطأ في الحفظ
        else:
            return 'substitution'   # استبدال كامل
    
    def calculate_error_severity(self, expected_word, actual_word):
        """حساب درجة خطورة الخطأ"""
        if not actual_word or not expected_word:
            return 'high'
        
        similarity = ratio(expected_word, actual_word)
        
        if similarity > 0.8:
            return 'low'
        elif similarity > 0.5:
            return 'medium'
        else:
            return 'high'
    
    def detect_tajweed_errors(self, transcribed_text, reference_text):
        """كشف أخطاء التجويد (تحليل أولي)"""
        tajweed_errors = []
        
        try:
            # قواعد التجويد الأساسية
            tajweed_rules = {
                'madd': ['آ', 'او', 'اي'],  # المد
                'ghunnah': ['ن', 'م'],      # الغنة
                'qalqalah': ['ق', 'ط', 'ب', 'ج', 'د'],  # القلقلة
                'idgham': ['يرملون'],       # الإدغام
            }
            
            # تحليل بسيط لقواعد التجويد
            for rule_name, rule_chars in tajweed_rules.items():
                for char in rule_chars:
                    if char in reference_text and char not in transcribed_text:
                        tajweed_errors.append({
                            'rule': rule_name,
                            'character': char,
                            'type': 'tajweed',
                            'severity': 'medium'
                        })
            
            return tajweed_errors
            
        except Exception as e:
            logger.error(f"خطأ في كشف أخطاء التجويد: {str(e)}")
            return []
    
    def generate_detailed_report(self, comparison_result, surah, ayah_start, ayah_end):
        """إنشاء تقرير مفصل للأخطاء"""
        try:
            report = {
                'summary': {
                    'surah': surah.name_arabic,
                    'ayah_range': f"{ayah_start}-{ayah_end}",
                    'accuracy_score': comparison_result['accuracy_score'],
                    'total_errors': len(comparison_result['errors']),
                },
                'errors_by_type': {},
                'errors_by_severity': {},
                'detailed_errors': comparison_result['errors']
            }
            
            # تجميع الأخطاء حسب النوع
            for error in comparison_result['errors']:
                error_type = error['type']
                if error_type not in report['errors_by_type']:
                    report['errors_by_type'][error_type] = 0
                report['errors_by_type'][error_type] += 1
            
            # تجميع الأخطاء حسب درجة الخطورة
            for error in comparison_result['errors']:
                severity = error['severity']
                if severity not in report['errors_by_severity']:
                    report['errors_by_severity'][severity] = 0
                report['errors_by_severity'][severity] += 1
            
            return report
            
        except Exception as e:
            logger.error(f"خطأ في إنشاء التقرير المفصل: {str(e)}")
            raise

