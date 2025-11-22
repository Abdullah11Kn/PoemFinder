import re

def normalize_arabic(text: str) -> str:
    """
    Normalize Arabic text by unifying characters and removing diacritics.
    
    Operations:
    1. Remove diacritics (Tashkeel).
    2. Remove Tatweel (Kashida).
    3. Unify Alef forms (أ, إ, آ -> ا).
    4. Unify Taa Marbuta (ة -> ه).
    5. Unify Ya forms (ى -> ي).
    """
    if not text:
        return ""
        
    text = str(text)
    
    # Remove diacritics
    text = re.sub(r'[\u064B-\u065F\u0670]', '', text)
    
    # Remove Tatweel (Kashida)
    text = re.sub(r'\u0640', '', text)
    
    # Unify Alef
    text = re.sub(r'[أإآ]', 'ا', text)
    
    # Unify Taa Marbuta
    text = re.sub(r'ة', 'ه', text)
    
    # Unify Ya (Optional: sometimes ى is kept as ى, but for search unification is better)
    text = re.sub(r'ى', 'ي', text)
    
    return text.strip()
