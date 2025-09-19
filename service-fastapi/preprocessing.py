from camel_tools.utils.charmap import CharMapper
from camel_tools.utils.normalize import (
    normalize_alef_ar,
    normalize_teh_marbuta_ar,
    normalize_alef_maksura_ar
)


cleaner = CharMapper.builtin_mapper('arclean')


def clean_arabic(name):
    if not isinstance(name, str):
        return ""

    # Normalize Unicode
    name = unicodedata.normalize('NFKC', name)

    # Remove diacritics (tashkeel)
    # Arabic diacritics unicode range:  0x064B-0x065F
    name = re.sub(r'[\u064B-\u065F]', '', name)

    # Normalize common variants to bare letters
    # Examples:
    # أ, إ, آ → ا
    name = re.sub(r'[أإآا]', 'ا', name)
    # Replace ة (ta marbuta) with ه or ت if you want
    name = re.sub(r'ة', 'ه', name)
    # Replace final yeh (ى) with ي
    name = re.sub(r'ى', 'ي', name)
    # Remove tatweel (ـ)
    name = re.sub(r'ـ', '', name)

    # Remove punctuation and digits (optional)
    name = re.sub(r'[^\w\s]', '', name)
    name = re.sub(r'\d+', '', name)

    # Strip extra spaces
    name = name.strip()
    name = re.sub(r'\s+', ' ', name)

    return name


# Latin normalization function
def clean_latin(name):
    if not isinstance(name, str):
        return ""

    name = unicodedata.normalize('NFKD', name)
    name = ''.join([c for c in name if not unicodedata.combining(c)])
    name = name.lower()
    name = re.sub(r'[^\w\s]', '', name)
    name = re.sub(r'\d+', '', name)
    name = name.strip()
    name = re.sub(r'\s+', ' ', name)

    return name



def normalize_arabic_name(name: str) -> str:
    if not isinstance(name, str) or not name.strip():
        return ""

    # 1. Unicode normalization
    from camel_tools.utils.normalize import normalize_unicode
    name = normalize_unicode(name)

    # 2. Remove diacritics
    from camel_tools.utils.dediac import dediac_ar
    name = dediac_ar(name)

    # 3. Normalize letter variants (define your functions or import them)
    name = normalize_alef_ar(name)
    name = normalize_teh_marbuta_ar(name)
    name = normalize_alef_maksura_ar(name)

    # 4. Clean with arclean mapper
    name = cleaner.map_string(name)

    # 5. Collapse multiple spaces
    name = ' '.join(name.split())

    return name


def remove_diacritics(text):
    arabic_diacritics = re.compile("""
        ّ    | # Shadda
        َ    | # Fatha
        ً    | # Tanwin Fath
        ُ    | # Damma
        ٌ    | # Tanwin Damm
        ِ    | # Kasra
        ٍ    | # Tanwin Kasr
        ْ    | # Sukun
        ـ      # Tatwil/Kashida
    """, re.VERBOSE)
    return re.sub(arabic_diacritics, '', text).strip()



def split_compound_names(name):
    if pd.isna(name) or name == 'Unknown':
        return 'Unknown'

    # Tunisian prefixes list
    prefixes = [
        'عبد', 'محمد', 'أحمد', 'السيد', 'الشيخ', 'سيدي', 'مولاي',
        'نور', 'صلاح', 'خير', 'سيف', 'شرف', 'فخر', 'نصر', 'تقي', 'فاطمة',
        'بن', 'بنت', 'أبو', 'أم', 'ابن', 'ابنة', 'آل', 'أولاد',
        'حاج', 'حاجة', 'سي', 'لالة', 'الصغير', 'الكبير'
    ]

    # Sort prefixes by length (longer first) to prioritize specific matches
    prefixes = sorted(prefixes, key=len, reverse=True)
    name = name.strip()

    # Improved splitting logic
    for prefix in prefixes:
        if name.startswith(prefix):
            remaining = name[len(prefix):].strip()
            # Check if the remaining part is at least two letters and not just a single character
            if len(remaining) > 1 and not remaining.startswith(' '):
                # Perform the split
                return f"{prefix} {split_compound_names(remaining)}"

    return name


def normalize_names(name: str) -> str:
    if not name:
        return ""

    # Remove diacritics
    name = re.sub(r'[\u064B-\u065F\u0670\u0640]', '', name)

    # Normalize Alef variations
    name = re.sub(r'[أإآ]', 'ا', name)

    # Normalize Ya variations
    name = re.sub(r'[ي]', 'ى', name)

    # Remove any non-Arabic letters or spaces
    name = re.sub(r'[^\u0600-\u06FF\s]', '', name)

    # Remove extra spaces
    name = ' '.join(name.split())

    return name.strip()