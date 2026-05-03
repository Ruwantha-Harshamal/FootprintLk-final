# =============================================================================
# SINHALA GRAPHEME MAP & VARIANT RULES
# =============================================================================
# Character-by-character Sinhala → Latin transliteration mapping, plus rules
# for generating spelling variants from romanized Sinhala text.
# =============================================================================

"""
Sinhala Grapheme Map & Variant Rules

This module provides:
- SINHALA_VOWELS: Independent vowel characters → Latin
- SINHALA_CONSONANTS: Consonant characters → Latin
- SINHALA_VOWEL_SIGNS: Dependent vowel signs → Latin modifier
- SINHALA_SPECIAL: Virama (al-lakuna), anusvara, visarga
- grapheme_transliterate(word): Character-level Sinhala → Latin conversion
- VARIANT_RULES / VARIANT_RULES_EXTENDED: Spelling variant generation
- SINHALA_UNICODE_START/END: Constants for Sinhala detection
- is_sinhala_char(): Helper function for character detection

Example:
    >>> from grapheme_map import grapheme_transliterate, is_sinhala_char
    >>> grapheme_transliterate('ධනුක')
    'dhanuka'
    >>> is_sinhala_char('ක')
    True
"""


# =============================================================================
# SINHALA UNICODE RANGE
# =============================================================================

SINHALA_UNICODE_START = 0x0D80  # Start of Sinhala Unicode block
SINHALA_UNICODE_END = 0x0DFF    # End of Sinhala Unicode block


# =============================================================================
# SINHALA → LATIN CHARACTER MAPS
# =============================================================================

# Independent vowels (used at the start of a word / syllable)
SINHALA_VOWELS = {
    '\u0d85': 'a',     # අ
    '\u0d86': 'aa',    # ආ
    '\u0d87': 'ae',    # ඇ
    '\u0d88': 'aae',   # ඈ
    '\u0d89': 'i',     # ඉ
    '\u0d8a': 'ii',    # ඊ
    '\u0d8b': 'u',     # උ
    '\u0d8c': 'uu',    # ඌ
    '\u0d8d': 'ri',    # ඍ
    '\u0d8e': 'rii',   # ඎ
    '\u0d8f': 'lu',    # ඏ
    '\u0d90': 'luu',   # ඐ
    '\u0d91': 'e',     # එ
    '\u0d92': 'ee',    # ඒ
    '\u0d93': 'ai',    # ඓ
    '\u0d94': 'o',     # ඔ
    '\u0d95': 'oo',    # ඕ
    '\u0d96': 'au',    # ඖ
}

# Consonants (each inherently carries an 'a' sound unless modified)
SINHALA_CONSONANTS = {
    '\u0d9a': 'ka',    # ක
    '\u0d9b': 'kha',   # ඛ
    '\u0d9c': 'ga',    # ග
    '\u0d9d': 'gha',   # ඝ
    '\u0d9e': 'nga',   # ඞ
    '\u0d9f': 'nnga',  # ඟ
    '\u0da0': 'cha',   # ච
    '\u0da1': 'chha',  # ඡ
    '\u0da2': 'ja',    # ජ
    '\u0da3': 'jha',   # ඣ
    '\u0da4': 'nya',   # ඤ
    '\u0da5': 'jnya',  # ඥ
    '\u0da6': 'nyja',  # ඦ
    '\u0da7': 'ta',    # ට
    '\u0da8': 'tha',   # ඨ
    '\u0da9': 'da',    # ඩ
    '\u0daa': 'dha',   # ඪ
    '\u0dab': 'na',    # ණ
    '\u0dac': 'nda',   # ඬ
    '\u0dad': 'tha',   # ත
    '\u0dae': 'thha',  # ථ
    '\u0daf': 'da',    # ද
    '\u0db0': 'dha',   # ධ
    '\u0db1': 'na',    # න
    '\u0db3': 'nda',   # ඳ
    '\u0db4': 'pa',    # ප
    '\u0db5': 'pha',   # ඵ
    '\u0db6': 'ba',    # බ
    '\u0db7': 'bha',   # භ
    '\u0db8': 'ma',    # ම
    '\u0db9': 'mba',   # ඹ
    '\u0dba': 'ya',    # ය
    '\u0dbb': 'ra',    # ර
    '\u0dbd': 'la',    # ල
    '\u0dc0': 'va',    # ව
    '\u0dc1': 'sha',   # ශ
    '\u0dc2': 'sha',   # ෂ
    '\u0dc3': 'sa',    # ස
    '\u0dc4': 'ha',    # හ
    '\u0dc5': 'la',    # ළ
    '\u0dc6': 'fa',    # ෆ
}

# Dependent vowel signs (modify the inherent 'a' of a consonant)
SINHALA_VOWEL_SIGNS = {
    '\u0dca': '',      # ් (virama / al-lakuna — kills inherent 'a')
    '\u0dcf': 'aa',    # ා
    '\u0dd0': 'ae',    # ැ
    '\u0dd1': 'aae',   # ෑ
    '\u0dd2': 'i',     # ි
    '\u0dd3': 'ii',    # ී
    '\u0dd4': 'u',     # ු
    '\u0dd6': 'uu',    # ූ
    '\u0dd8': 'ri',    # ෘ
    '\u0dd9': 'e',     # ෙ
    '\u0dda': 'ee',    # ේ
    '\u0ddb': 'ai',    # ෛ
    '\u0ddc': 'o',     # ො
    '\u0ddd': 'oo',    # ෝ
    '\u0dde': 'au',    # ෞ
    '\u0ddf': 'lu',    # ෟ
}

# Special characters
SINHALA_SPECIAL = {
    '\u0d82': 'n',     # ං (anusvara)
    '\u0d83': 'h',     # ඃ (visarga)
}


def grapheme_transliterate(word: str) -> str:
    """
    Transliterate a Sinhala word to Latin script character-by-character.

    Uses the grapheme tables above.  Each consonant carries an inherent 'a'
    which is stripped when followed by a vowel sign or virama.

    Args:
        word: A single Sinhala word

    Returns:
        str: Romanized Latin string (lowercase)
    """
    result = []
    i = 0
    chars = list(word)
    length = len(chars)

    while i < length:
        ch = chars[i]
        code = ord(ch)

        # Not a Sinhala character — keep as-is
        if not (SINHALA_UNICODE_START <= code <= SINHALA_UNICODE_END):
            result.append(ch)
            i += 1
            continue

        # Independent vowel
        if ch in SINHALA_VOWELS:
            result.append(SINHALA_VOWELS[ch])
            i += 1
            continue

        # Special (anusvara / visarga)
        if ch in SINHALA_SPECIAL:
            result.append(SINHALA_SPECIAL[ch])
            i += 1
            continue

        # Consonant
        if ch in SINHALA_CONSONANTS:
            base = SINHALA_CONSONANTS[ch]          # e.g. 'ka'
            consonant_only = base[:-1] if base.endswith('a') else base  # 'k'

            # Look ahead for a vowel sign or virama
            if i + 1 < length and chars[i + 1] in SINHALA_VOWEL_SIGNS:
                sign = chars[i + 1]
                modifier = SINHALA_VOWEL_SIGNS[sign]
                if modifier == '':
                    # Virama — just the bare consonant, no vowel
                    result.append(consonant_only)
                else:
                    result.append(consonant_only + modifier)
                i += 2
            else:
                # No modifier — use the full syllable with inherent 'a'
                result.append(base)
                i += 1
            continue

        # Vowel sign appearing without a preceding consonant (rare)
        if ch in SINHALA_VOWEL_SIGNS:
            result.append(SINHALA_VOWEL_SIGNS[ch])
            i += 1
            continue

        # Unknown Sinhala codepoint — skip
        i += 1

    return ''.join(result).lower()


# =============================================================================
# VARIANT RULES (Dictionary Format)
# =============================================================================
# Rules for generating common spelling alternatives.
# These account for different romanization conventions and common variations
# in Sri Lankan English spellings.
#
# Format: source pattern -> primary simplified variant
# This dictionary format enables efficient lookup for common romanization
# patterns used in Sri Lankan names and locations.
# =============================================================================

VARIANT_RULES = {
    # Vowel length variations (long vowels → short vowels)
    # These simplifications handle common spelling variations in Sri Lankan names
    'aa': 'a',      # e.g., 'kamaal' → 'kamal'
    'ee': 'i',      # e.g., 'suneel' → 'sunil'
    'oo': 'u',      # e.g., 'roohaan' → 'ruhan'
    
    # Aspirated consonant simplifications
    # Common in Sri Lankan romanization where aspiration is often dropped
    'th': 't',      # e.g., 'thilak' → 'tilak'
    'dh': 'd',      # e.g., 'dharma' → 'darma'
    'sh': 's',      # e.g., 'shantha' → 'santa'
    'ch': 'c',      # e.g., 'chandra' → 'candra'
}

# Extended variant rules for comprehensive variant generation
# Maps source patterns to all possible alternatives
VARIANT_RULES_EXTENDED = {
    # Vowel length variations (aa ↔ a)
    'aa': ['a', 'ah'],
    'ee': ['e', 'i', 'ey'],
    'ii': ['i', 'ee', 'y'],
    'oo': ['o', 'u'],
    'uu': ['u', 'oo'],
    
    # Consonant variations
    'th': ['t', 'd'],
    'dh': ['d', 'th'],
    'sh': ['s', 'ch'],
    'ch': ['c', 'tch'],
    'ph': ['p', 'f'],
    'bh': ['b'],
    'kh': ['k', 'c'],
    'gh': ['g'],
    
    # Name-specific variations
    'v': ['w'],
    'w': ['v'],
    'j': ['g', 'dj'],
    'y': ['i', 'ie'],
    
    # Common suffix variations
    'ka': ['ke', 'ga'],
    'na': ['ne'],
    'ra': ['re'],
    'la': ['le'],
    'ya': ['ia', 'iya'],
    
    # Common endings
    'an': ['en', 'on'],
    'am': ['em', 'um'],
    'ar': ['er', 'or'],
    'al': ['el', 'ol'],
}


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def is_sinhala_char(char: str) -> bool:
    """
    Check if a single character is in the Sinhala Unicode range.
    
    Args:
        char: A single character to check
        
    Returns:
        bool: True if character is Sinhala, False otherwise
        
    Example:
        >>> is_sinhala_char('ක')
        True
        >>> is_sinhala_char('a')
        False
    """
    if not char:
        return False
    code_point = ord(char[0])
    return SINHALA_UNICODE_START <= code_point <= SINHALA_UNICODE_END
