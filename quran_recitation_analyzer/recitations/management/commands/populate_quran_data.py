from django.core.management.base import BaseCommand
from recitations.models import Surah, QuranText

class Command(BaseCommand):
    help = 'إضافة بيانات السور والآيات إلى قاعدة البيانات'

    def handle(self, *args, **options):
        self.stdout.write('بدء إضافة بيانات القرآن الكريم...')
        
        # بيانات السور (عينة من السور الأولى)
        surahs_data = [
            {'number': 1, 'name_arabic': 'الفاتحة', 'name_english': 'Al-Fatiha', 'total_ayahs': 7, 'revelation_type': 'meccan'},
            {'number': 2, 'name_arabic': 'البقرة', 'name_english': 'Al-Baqarah', 'total_ayahs': 286, 'revelation_type': 'medinan'},
            {'number': 3, 'name_arabic': 'آل عمران', 'name_english': 'Aal-E-Imran', 'total_ayahs': 200, 'revelation_type': 'medinan'},
            {'number': 4, 'name_arabic': 'النساء', 'name_english': 'An-Nisa', 'total_ayahs': 176, 'revelation_type': 'medinan'},
            {'number': 5, 'name_arabic': 'المائدة', 'name_english': 'Al-Maidah', 'total_ayahs': 120, 'revelation_type': 'medinan'},
            {'number': 6, 'name_arabic': 'الأنعام', 'name_english': 'Al-Anaam', 'total_ayahs': 165, 'revelation_type': 'meccan'},
            {'number': 7, 'name_arabic': 'الأعراف', 'name_english': 'Al-Araf', 'total_ayahs': 206, 'revelation_type': 'meccan'},
            {'number': 8, 'name_arabic': 'الأنفال', 'name_english': 'Al-Anfal', 'total_ayahs': 75, 'revelation_type': 'medinan'},
            {'number': 9, 'name_arabic': 'التوبة', 'name_english': 'At-Taubah', 'total_ayahs': 129, 'revelation_type': 'medinan'},
            {'number': 10, 'name_arabic': 'يونس', 'name_english': 'Yunus', 'total_ayahs': 109, 'revelation_type': 'meccan'},
            {'number': 11, 'name_arabic': 'هود', 'name_english': 'Hud', 'total_ayahs': 123, 'revelation_type': 'meccan'},
            {'number': 12, 'name_arabic': 'يوسف', 'name_english': 'Yusuf', 'total_ayahs': 111, 'revelation_type': 'meccan'},
            {'number': 13, 'name_arabic': 'الرعد', 'name_english': 'Ar-Rad', 'total_ayahs': 43, 'revelation_type': 'medinan'},
            {'number': 14, 'name_arabic': 'إبراهيم', 'name_english': 'Ibrahim', 'total_ayahs': 52, 'revelation_type': 'meccan'},
            {'number': 15, 'name_arabic': 'الحجر', 'name_english': 'Al-Hijr', 'total_ayahs': 99, 'revelation_type': 'meccan'},
            {'number': 16, 'name_arabic': 'النحل', 'name_english': 'An-Nahl', 'total_ayahs': 128, 'revelation_type': 'meccan'},
            {'number': 17, 'name_arabic': 'الإسراء', 'name_english': 'Al-Isra', 'total_ayahs': 111, 'revelation_type': 'meccan'},
            {'number': 18, 'name_arabic': 'الكهف', 'name_english': 'Al-Kahf', 'total_ayahs': 110, 'revelation_type': 'meccan'},
            {'number': 19, 'name_arabic': 'مريم', 'name_english': 'Maryam', 'total_ayahs': 98, 'revelation_type': 'meccan'},
            {'number': 20, 'name_arabic': 'طه', 'name_english': 'Ta-Ha', 'total_ayahs': 135, 'revelation_type': 'meccan'},
        ]
        
        # إضافة السور
        for surah_data in surahs_data:
            surah, created = Surah.objects.get_or_create(
                number=surah_data['number'],
                defaults=surah_data
            )
            if created:
                self.stdout.write(f'تم إضافة السورة: {surah.name_arabic}')
            else:
                self.stdout.write(f'السورة موجودة مسبقاً: {surah.name_arabic}')
        
        # إضافة نصوص سورة الفاتحة كمثال
        fatiha = Surah.objects.get(number=1)
        fatiha_verses = [
            'بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ',
            'الْحَمْدُ لِلَّهِ رَبِّ الْعَالَمِينَ',
            'الرَّحْمَٰنِ الرَّحِيمِ',
            'مَالِكِ يَوْمِ الدِّينِ',
            'إِيَّاكَ نَعْبُدُ وَإِيَّاكَ نَسْتَعِينُ',
            'اهْدِنَا الصِّرَاطَ الْمُسْتَقِيمَ',
            'صِرَاطَ الَّذِينَ أَنْعَمْتَ عَلَيْهِمْ غَيْرِ الْمَغْضُوبِ عَلَيْهِمْ وَلَا الضَّالِّينَ'
        ]
        
        for i, verse_text in enumerate(fatiha_verses, 1):
            # إضافة النص لقراءة حفص
            quran_text, created = QuranText.objects.get_or_create(
                surah=fatiha,
                ayah_number=i,
                qiraat='hafs',
                defaults={'text': verse_text}
            )
            if created:
                self.stdout.write(f'تم إضافة آية {i} من الفاتحة (حفص)')
        
        # إضافة بعض آيات من سورة البقرة كمثال
        baqarah = Surah.objects.get(number=2)
        baqarah_verses = [
            'الم',
            'ذَٰلِكَ الْكِتَابُ لَا رَيْبَ ۛ فِيهِ ۛ هُدًى لِّلْمُتَّقِينَ',
            'الَّذِينَ يُؤْمِنُونَ بِالْغَيْبِ وَيُقِيمُونَ الصَّلَاةَ وَمِمَّا رَزَقْنَاهُمْ يُنفِقُونَ',
            'وَالَّذِينَ يُؤْمِنُونَ بِمَا أُنزِلَ إِلَيْكَ وَمَا أُنزِلَ مِن قَبْلِكَ وَبِالْآخِرَةِ هُمْ يُوقِنُونَ',
            'أُولَٰئِكَ عَلَىٰ هُدًى مِّن رَّبِّهِمْ ۖ وَأُولَٰئِكَ هُمُ الْمُفْلِحُونَ'
        ]
        
        for i, verse_text in enumerate(baqarah_verses, 1):
            quran_text, created = QuranText.objects.get_or_create(
                surah=baqarah,
                ayah_number=i,
                qiraat='hafs',
                defaults={'text': verse_text}
            )
            if created:
                self.stdout.write(f'تم إضافة آية {i} من البقرة (حفص)')
        
        self.stdout.write(
            self.style.SUCCESS('تم إكمال إضافة بيانات القرآن الكريم بنجاح!')
        )

