"""
معالج الصوت لتحليل التلاوات القرآنية
يستخدم Wav2Vec2 لتحويل الصوت إلى نص
"""

import torch
import librosa
import soundfile as sf
from transformers import Wav2Vec2ForCTC, Wav2Vec2Tokenizer, Wav2Vec2Processor
import numpy as np
from django.conf import settings
import os
import logging

logger = logging.getLogger(__name__)

class AudioProcessor:
    """معالج الصوت الرئيسي"""
    
    def __init__(self):
        self.model = None
        self.processor = None
        self.tokenizer = None
        self.sample_rate = 16000
        self.load_model()
    
    def load_model(self):
        """تحميل نموذج Wav2Vec2"""
        try:
            # استخدام نموذج عربي مدرب مسبقاً
            model_name = "jonatasgrosman/wav2vec2-large-xlsr-53-arabic"
            
            self.processor = Wav2Vec2Processor.from_pretrained(model_name)
            self.model = Wav2Vec2ForCTC.from_pretrained(model_name)
            self.tokenizer = Wav2Vec2Tokenizer.from_pretrained(model_name)
            
            logger.info(f"تم تحميل النموذج بنجاح: {model_name}")
            
        except Exception as e:
            logger.error(f"خطأ في تحميل النموذج: {str(e)}")
            raise
    
    def preprocess_audio(self, audio_file_path):
        """معالجة ملف الصوت قبل التحليل"""
        try:
            # قراءة ملف الصوت
            audio, sr = librosa.load(audio_file_path, sr=self.sample_rate)
            
            # تطبيع الصوت
            audio = librosa.util.normalize(audio)
            
            # إزالة الصمت من البداية والنهاية
            audio, _ = librosa.effects.trim(audio, top_db=20)
            
            return audio
            
        except Exception as e:
            logger.error(f"خطأ في معالجة الصوت: {str(e)}")
            raise
    
    def transcribe_audio(self, audio_file_path):
        """تحويل الصوت إلى نص"""
        try:
            # معالجة الصوت
            audio = self.preprocess_audio(audio_file_path)
            
            # تحضير البيانات للنموذج
            inputs = self.processor(audio, sampling_rate=self.sample_rate, return_tensors="pt", padding=True)
            
            # التنبؤ
            with torch.no_grad():
                logits = self.model(inputs.input_values).logits
            
            # فك التشفير
            predicted_ids = torch.argmax(logits, dim=-1)
            transcription = self.processor.batch_decode(predicted_ids)[0]
            
            # تنظيف النص
            transcription = self.clean_transcription(transcription)
            
            logger.info(f"تم تحويل الصوت إلى نص بنجاح: {transcription[:50]}...")
            
            return transcription
            
        except Exception as e:
            logger.error(f"خطأ في تحويل الصوت إلى نص: {str(e)}")
            raise
    
    def clean_transcription(self, text):
        """تنظيف النص المستخرج"""
        # إزالة المسافات الزائدة
        text = ' '.join(text.split())
        
        # إزالة الرموز غير المرغوب فيها
        unwanted_chars = ['[UNK]', '<pad>', '<s>', '</s>']
        for char in unwanted_chars:
            text = text.replace(char, '')
        
        return text.strip()
    
    def extract_audio_features(self, audio_file_path):
        """استخراج ميزات الصوت للتحليل المتقدم"""
        try:
            audio = self.preprocess_audio(audio_file_path)
            
            features = {}
            
            # استخراج MFCC
            mfcc = librosa.feature.mfcc(y=audio, sr=self.sample_rate, n_mfcc=13)
            features['mfcc'] = mfcc
            
            # استخراج Spectral Centroid
            spectral_centroids = librosa.feature.spectral_centroid(y=audio, sr=self.sample_rate)[0]
            features['spectral_centroid'] = spectral_centroids
            
            # استخراج Zero Crossing Rate
            zcr = librosa.feature.zero_crossing_rate(audio)[0]
            features['zcr'] = zcr
            
            # استخراج Chroma
            chroma = librosa.feature.chroma_stft(y=audio, sr=self.sample_rate)
            features['chroma'] = chroma
            
            return features
            
        except Exception as e:
            logger.error(f"خطأ في استخراج ميزات الصوت: {str(e)}")
            raise
    
    def detect_pauses(self, audio_file_path, threshold_db=-40):
        """كشف الوقفات في التلاوة"""
        try:
            audio = self.preprocess_audio(audio_file_path)
            
            # تحويل إلى ديسيبل
            audio_db = librosa.amplitude_to_db(np.abs(audio))
            
            # العثور على الوقفات
            pauses = []
            in_pause = False
            pause_start = 0
            
            for i, db_value in enumerate(audio_db):
                if db_value < threshold_db and not in_pause:
                    # بداية وقفة
                    in_pause = True
                    pause_start = i
                elif db_value >= threshold_db and in_pause:
                    # نهاية وقفة
                    in_pause = False
                    pause_duration = (i - pause_start) / self.sample_rate
                    if pause_duration > 0.1:  # وقفات أطول من 0.1 ثانية
                        pauses.append({
                            'start': pause_start / self.sample_rate,
                            'end': i / self.sample_rate,
                            'duration': pause_duration
                        })
            
            return pauses
            
        except Exception as e:
            logger.error(f"خطأ في كشف الوقفات: {str(e)}")
            raise

