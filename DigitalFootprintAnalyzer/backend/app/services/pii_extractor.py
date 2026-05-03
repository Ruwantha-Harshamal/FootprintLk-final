# =============================================================================
# PII EXTRACTOR SERVICE
# =============================================================================
# Extracts Personally Identifiable Information from text using regex patterns
# and NER (Named Entity Recognition) for enhanced extraction.
# Phase 3: Integrated with NER engine for entity-based PII extraction.
# Designed for Sri Lankan context with local phone number formats.
# =============================================================================

"""
PII Extractor Service

This module provides regex-based and NER-based extraction of PII elements:
- Email addresses (RFC 5322 compliant pattern)
- Sri Lankan phone numbers (07X-XXXXXXX, +94 formats)
- URLs (general and social media platform specific)
- @mentions (social media handles)
- Named entities (PERSON, ORG, GPE/LOC) via NER (Phase 3)
- Post content analysis (Phase 3)

All phone numbers are normalized to E.164 format for consistency.

Example Usage:
    extractor = PIIExtractor()
    results = extractor.extract_all("Contact me at john@example.com or 0771234567")
    # Returns: {"emails": ["john@example.com"], "phones": ["+94771234567"], ...}
    
    # Phase 3: Extract from profile with posts
    profile = {"bio": "...", "posts": [...]}
    pii_items = extractor.extract_from_profile_deep(profile)
"""

import re
from typing import List, Dict, Any, Optional
from app.services.ner_engine import NEREngine


# =============================================================================
# PII EXTRACTOR CLASS
# =============================================================================

class PIIExtractor:
    """
    Extract Personally Identifiable Information from text.
    
    This class provides methods to identify and extract various types of PII
    from text input, with special consideration for Sri Lankan formats.
    
    Phase 3: Integrated with NER engine for entity-based extraction from
    profile bios and post content.
    
    Attributes:
        email_pattern: Compiled regex for email extraction
        phone_pattern: Compiled regex for Sri Lankan phone numbers
        url_pattern: Compiled regex for URL extraction
        mention_pattern: Compiled regex for @mention extraction
        social_url_patterns: Dict of platform-specific URL patterns
        ner_engine: NER engine for entity extraction (Phase 3)
    """
    
    def __init__(self):
        """
        Initialize the PII Extractor with compiled regex patterns and NER engine.
        
        Compiling patterns during initialization improves performance
        when processing multiple texts.
        
        Phase 3: Initializes NER engine for enhanced entity extraction.
        """
        # Initialize NER engine (Phase 3)
        try:
            self.ner_engine = NEREngine()
        except Exception as e:
            # Fallback if NER not available
            self.ner_engine = None
            print(f"Warning: NER engine not available: {e}")
        # ---------------------------------------------------------------------
        # EMAIL PATTERN (RFC 5322 Simplified)
        # ---------------------------------------------------------------------
        # Pattern explanation:
        # [a-zA-Z0-9._%+-]+  : Local part - letters, numbers, and special chars
        # @                   : Required @ symbol
        # [a-zA-Z0-9.-]+     : Domain name - letters, numbers, dots, hyphens
        # \.[a-zA-Z]{2,}     : TLD - dot followed by 2+ letters
        # ---------------------------------------------------------------------
        self.email_pattern = re.compile(
            r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}',
            re.IGNORECASE
        )
        
        # ---------------------------------------------------------------------
        # SRI LANKAN PHONE NUMBER PATTERNS
        # ---------------------------------------------------------------------
        # Sri Lankan phone formats supported:
        # 1. Mobile: 07X XXXXXXX (local format)
        # 2. Mobile with country code: +94 7X XXXXXXX or 0094 7X XXXXXXX
        # 3. With various separators: spaces, hyphens, dots
        # 
        # Pattern breakdown:
        # (?:\+94|0094|0)  : Country code (+94 or 0094) or local prefix (0)
        # [\s.-]?          : Optional separator (space, dot, or hyphen)
        # 7[0-9]           : Sri Lankan mobile prefix (70-79)
        # [\s.-]?          : Optional separator
        # [0-9]{3}         : First group of 3 digits
        # [\s.-]?          : Optional separator
        # [0-9]{4}         : Last group of 4 digits
        # ---------------------------------------------------------------------
        self.phone_pattern = re.compile(
            r'(?:\+94|0094|0)[\s.-]?7[0-9][\s.-]?[0-9]{3}[\s.-]?[0-9]{4}',
            re.IGNORECASE
        )
        
        # ---------------------------------------------------------------------
        # URL PATTERN
        # ---------------------------------------------------------------------
        # Pattern explanation:
        # https?://         : http:// or https://
        # (?:www\.)?        : Optional www. prefix
        # [^\s<>"{}|\\^`\[\]]+ : URL characters (excluding invalid ones)
        # ---------------------------------------------------------------------
        self.url_pattern = re.compile(
            r'https?://(?:www\.)?[^\s<>"{}|\\^`\[\]]+',
            re.IGNORECASE
        )
        
        # ---------------------------------------------------------------------
        # @MENTION PATTERN
        # ---------------------------------------------------------------------
        # Pattern explanation:
        # @                 : Required @ prefix
        # [a-zA-Z0-9_.]+    : Username characters (letters, numbers, underscore, dot)
        # Minimum 2 characters after @
        # ---------------------------------------------------------------------
        self.mention_pattern = re.compile(
            r'@[a-zA-Z0-9_.]{2,}',
            re.IGNORECASE
        )
        
        # ---------------------------------------------------------------------
        # DATE / BIRTHDAY PATTERNS
        # ---------------------------------------------------------------------
        # Matches common date formats that may indicate birthdays or
        # other personal date disclosures in bios.
        # ---------------------------------------------------------------------
        self.date_patterns = [
            # "Born on January 15, 1990" / "Birthday: 15 Jan 1990"
            re.compile(
                r'(?:born|birthday|bday|b-day|dob)[:\s]+([A-Za-z]+\s+\d{1,2}[,\s]+\d{4}|\d{1,2}[/\-.]\d{1,2}[/\-.]\d{2,4})',
                re.IGNORECASE
            ),
            # "Jan 15" / "15 January" standalone month-day (likely birthday in bio)
            re.compile(
                r'(?:born|birthday|bday|b-day|dob)[:\s]+([A-Za-z]+\s+\d{1,2})',
                re.IGNORECASE
            ),
            # Age pattern: "Age 25" / "25 years old" / "age: 30"
            re.compile(
                r'(?:age[:\s]+|)(\d{1,2})\s*(?:years?\s*old|yrs?\s*old|y/?o)',
                re.IGNORECASE
            ),
        ]
        
        # ---------------------------------------------------------------------
        # HASHTAG PATTERN
        # ---------------------------------------------------------------------
        self.hashtag_pattern = re.compile(
            r'#[a-zA-Z0-9_]{2,}',
            re.IGNORECASE
        )
        
        # ---------------------------------------------------------------------
        # SOCIAL MEDIA URL PATTERNS
        # ---------------------------------------------------------------------
        # Platform-specific patterns to identify social media profile URLs
        # ---------------------------------------------------------------------
        self.social_url_patterns = {
            "facebook": re.compile(
                r'(?:https?://)?(?:www\.)?facebook\.com/[a-zA-Z0-9._-]+',
                re.IGNORECASE
            ),
            "instagram": re.compile(
                r'(?:https?://)?(?:www\.)?instagram\.com/[a-zA-Z0-9._]+',
                re.IGNORECASE
            ),
            "twitter": re.compile(
                r'(?:https?://)?(?:www\.)?(?:twitter\.com|x\.com)/[a-zA-Z0-9_]+',
                re.IGNORECASE
            ),
            "linkedin": re.compile(
                r'(?:https?://)?(?:www\.)?linkedin\.com/in/[a-zA-Z0-9_-]+',
                re.IGNORECASE
            )
        }
    
    # =========================================================================
    # EXTRACTION METHODS
    # =========================================================================
    
    def extract_emails(self, text: str) -> List[str]:
        """
        Extract email addresses from text.
        
        Uses RFC 5322 simplified pattern to find email addresses.
        Duplicates are removed and results are lowercased.
        
        Args:
            text: Input text to search for emails
        
        Returns:
            List[str]: List of unique email addresses found
        
        Example:
            >>> extractor.extract_emails("Email: john@example.com")
            ['john@example.com']
        """
        if not text:
            return []
        
        matches = self.email_pattern.findall(text)
        # Remove duplicates and lowercase
        return list(set(email.lower() for email in matches))
    
    def extract_phones(self, text: str) -> List[str]:
        """
        Extract Sri Lankan phone numbers from text.
        
        Identifies phone numbers in various Sri Lankan formats and
        normalizes them to E.164 format (+94XXXXXXXXX).
        
        Args:
            text: Input text to search for phone numbers
        
        Returns:
            List[str]: List of unique phone numbers in E.164 format
        
        Example:
            >>> extractor.extract_phones("Call me at 0771234567")
            ['+94771234567']
        """
        if not text:
            return []
        
        matches = self.phone_pattern.findall(text)
        # Normalize all found numbers to E.164 format
        normalized = [self.normalize_phone(phone) for phone in matches]
        # Remove None values and duplicates
        return list(set(phone for phone in normalized if phone))
    
    def normalize_phone(self, phone: str) -> str:
        """
        Normalize a Sri Lankan phone number to E.164 format.
        
        E.164 format: +94XXXXXXXXX (country code + 9 digits)
        
        Conversion rules:
        - 07XXXXXXXX -> +947XXXXXXXX
        - +94 7X XXXX XXX -> +947XXXXXXXX
        - 0094 7X XXXX XXX -> +947XXXXXXXX
        
        Args:
            phone: Phone number in any Sri Lankan format
        
        Returns:
            str: Phone number in E.164 format, or empty string if invalid
        
        Example:
            >>> extractor.normalize_phone("077-123-4567")
            '+94771234567'
        """
        if not phone:
            return ""
        
        # Remove all non-digit characters except +
        cleaned = re.sub(r'[^\d+]', '', phone)
        
        # Handle different formats
        if cleaned.startswith('+94'):
            # Already has +94 country code
            number = cleaned[3:]
        elif cleaned.startswith('0094'):
            # Has 0094 country code
            number = cleaned[4:]
        elif cleaned.startswith('0'):
            # Local format starting with 0
            number = cleaned[1:]
        else:
            # Assume it's just the number without prefix
            number = cleaned
        
        # Validate: Sri Lankan mobile numbers should be 9 digits starting with 7
        if len(number) == 9 and number.startswith('7'):
            return f'+94{number}'
        
        return ""
    
    def extract_urls(self, text: str) -> List[str]:
        """
        Extract URLs from text.
        
        Finds general URLs in the text. Use extract_social_urls()
        for platform-specific extraction.
        
        Args:
            text: Input text to search for URLs
        
        Returns:
            List[str]: List of unique URLs found
        
        Example:
            >>> extractor.extract_urls("Visit https://example.com")
            ['https://example.com']
        """
        if not text:
            return []
        
        matches = self.url_pattern.findall(text)
        # Remove duplicates
        return list(set(matches))
    
    def extract_social_urls(self, text: str) -> Dict[str, List[str]]:
        """
        Extract social media platform URLs from text.
        
        Identifies URLs from specific social media platforms:
        - Facebook
        - Instagram
        - Twitter/X
        - LinkedIn
        
        Args:
            text: Input text to search for social URLs
        
        Returns:
            Dict[str, List[str]]: Dictionary with platform names as keys
                                  and lists of URLs as values
        
        Example:
            >>> extractor.extract_social_urls("fb.com/john instagram.com/john")
            {'facebook': ['facebook.com/john'], 'instagram': ['instagram.com/john']}
        """
        if not text:
            return {}
        
        results = {}
        for platform, pattern in self.social_url_patterns.items():
            matches = pattern.findall(text)
            if matches:
                results[platform] = list(set(matches))
        
        return results

    def _is_profile_field_noise(self, value: str, field_type: str = "") -> bool:
        """
        Detect whether a structured profile field value is actually platform UI
        chrome / notification text that leaked from page extraction.
        """
        if not value:
            return True

        v = value.strip()
        low = v.lower()

        if len(v) < 2:
            return True

        junk_exact = {
            "more", "all", "overview", "intro", "featured",
            "current city", "home town", "hometown", "location",
            "notifications", "unread", "mark as read", "earlier",
        }
        if low in junk_exact:
            return True

        ui_noise_patterns = [
            r"\ba device or location that you don't usually use\b",
            r"\byou approved a login\b",
            r"\bmark as read\b",
            r"\bunread\b",
            r"\bnotifications?\b",
            r"\bwelcome to\b",
            r"\bplease review\b",
            r"\bgo to feed\b",
            r"\bvisit help centre\b",
            r"\bfind friends\b",
            r"\bnew earlier\b",
            r"\bposts?\s+find friends\b",
        ]
        for pat in ui_noise_patterns:
            if re.search(pat, low, re.IGNORECASE):
                return True

        if field_type in {"workplace", "education"}:
            if "..." in v and not re.search(r'(university|college|school|institute|company|ltd|inc|pvt|group|works?\s+at|stud(?:y|ied|ies))', low):
                return True
            if re.search(r'^[\W_]*[a-z]+(?:\s+[a-z]+){4,}[\W_]*$', low) and not re.search(r'(university|college|school|institute|company|ltd|inc|pvt|group)', low):
                return True

        max_len_by_field = {
            "location": 120,
            "hometown": 100,
            "workplace": 120,
            "education": 120,
            "relationship_status": 60,
        }
        max_len = max_len_by_field.get(field_type, 140)
        if len(v) > max_len:
            return True

        if field_type == "relationship_status":
            relationship_junk = {
                "all likes", "likes", "all", "more", "see more",
                "followers", "following", "friends", "photos", "videos", "reels", "posts"
            }
            if low in relationship_junk:
                return True
            if re.search(r'\b(all\s+likes|likes|followers?|following|friends?|photos?|videos?|reels?|posts?)\b', low):
                return True

        return False
    
    def extract_mentions(self, text: str) -> List[str]:
        """
        Extract @mentions from text.
        
        Finds social media style @mentions (e.g., @username).
        
        Args:
            text: Input text to search for mentions
        
        Returns:
            List[str]: List of unique mentions (including @ symbol)
        
        Example:
            >>> extractor.extract_mentions("Contact @john_doe")
            ['@john_doe']
        """
        if not text:
            return []
        
        matches = self.mention_pattern.findall(text)
        # Remove duplicates, preserve case
        return list(set(matches))
    
    def extract_all(self, text: str) -> Dict[str, Any]:
        """
        Extract all types of PII from text.
        
        Comprehensive extraction that runs all individual extractors
        and returns a combined result.
        
        Args:
            text: Input text to analyze
        
        Returns:
            Dict[str, Any]: Dictionary containing all extracted PII:
                - emails: List of email addresses
                - phones: List of phone numbers (E.164 format)
                - urls: List of general URLs
                - social_urls: Dict of platform-specific URLs
                - mentions: List of @mentions
        
        Example:
            >>> extractor.extract_all("Email john@test.com, call 0771234567")
            {
                'emails': ['john@test.com'],
                'phones': ['+94771234567'],
                'urls': [],
                'social_urls': {},
                'mentions': []
            }
        """
        return {
            "emails": self.extract_emails(text),
            "phones": self.extract_phones(text),
            "urls": self.extract_urls(text),
            "social_urls": self.extract_social_urls(text),
            "mentions": self.extract_mentions(text)
        }
    
    def extract_from_profile(self, profile: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Extract PII from a profile object obtained from search results.
        
        Args:
            profile: Profile dictionary with keys like name, bio, username, location, etc.
        
        Returns:
            List[Dict]: List of PII items with metadata:
                - type: email, phone, address, location, username, workplace
                - value: extracted value
                - platform: source platform
                - source_url: profile URL
                - context: where it was found
                - risk_level: low, medium, high, critical
        
        Example:
            >>> profile = {"name": "John", "bio": "Email: john@test.com", "platform": "facebook"}
            >>> extractor.extract_from_profile(profile)
            [
                {
                    "type": "email",
                    "value": "john@test.com",
                    "platform": "facebook",
                    "source_url": "...",
                    "context": "Found in bio: Email: john@test.com",
                    "risk_level": "high"
                }
            ]
        """
        pii_items = []
        
        platform = profile.get('platform', 'unknown')
        source_url = profile.get('profile_url', '')
        
        # Extract from bio
        bio = profile.get('bio', '')
        if bio:
            # Email extraction
            emails = self.extract_emails(bio)
            for email in emails:
                pii_items.append({
                    "type": "email",
                    "value": email,
                    "platform": platform,
                    "source_url": source_url,
                    "context": f"Found in bio: {bio[:100]}" + ("..." if len(bio) > 100 else ""),
                    "risk_level": "high"
                })
            
            # Phone extraction
            phones = self.extract_phones(bio)
            for phone in phones:
                pii_items.append({
                    "type": "phone",
                    "value": phone,
                    "platform": platform,
                    "source_url": source_url,
                    "context": f"Found in bio: {bio[:100]}" + ("..." if len(bio) > 100 else ""),
                    "risk_level": "critical"
                })
            
            # URL extraction
            urls = self.extract_urls(bio)
            for url in urls:
                pii_items.append({
                    "type": "url",
                    "value": url,
                    "platform": platform,
                    "source_url": source_url,
                    "context": "Found in bio",
                    "risk_level": "low"
                })
        
        # Extract location
        if profile.get('location'):
            pii_items.append({
                "type": "location",
                "value": profile['location'],
                "platform": platform,
                "source_url": source_url,
                "context": "Profile location field",
                "risk_level": "medium"
            })
        
        # Extract workplace
        if profile.get('workplace'):
            pii_items.append({
                "type": "workplace",
                "value": profile['workplace'],
                "platform": platform,
                "source_url": source_url,
                "context": "Profile work field",
                "risk_level": "low"
            })
        
        # Extract username
        if profile.get('username'):
            pii_items.append({
                "type": "username",
                "value": profile['username'],
                "platform": platform,
                "source_url": source_url,
                "context": "Profile username",
                "risk_level": "low"
            })
        
        return pii_items

    # =========================================================================
    # PHASE 3: ENHANCED PII EXTRACTION WITH NER
    # =========================================================================
    
    def extract_from_profile_deep(self, profile: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Phase 3: Deep PII extraction from profile using NER and post content analysis.
        
        Extracts PII from:
        1. Profile bio (regex + NER)
        2. Profile posts (regex + NER) - Phase 2 data
        3. Post captions, hashtags, locations
        4. Named entities (PERSON, ORG, GPE)
        
        Args:
            profile: Profile dictionary with keys:
                - bio: Profile biography
                - posts: List of post dictionaries (Phase 2)
                - location: Profile location
                - workplace: Profile workplace
                - username: Profile username
                - platform: Platform name
                - profile_url: Profile URL
        
        Returns:
            List[Dict]: List of PII items with enhanced metadata:
                - type: email, phone, person_name, organization, location, etc.
                - value: Extracted value
                - platform: Source platform
                - source: bio, post_caption, post_location, etc.
                - source_url: URL where found
                - context: Surrounding text/context
                - risk_level: low, medium, high, critical
                - entity_label: NER label (PERSON, ORG, GPE, etc.)
                - confidence: Confidence score (if available)
        
        Example:
            >>> profile = {
            ...     "bio": "John Silva, Software Engineer at SLIIT",
            ...     "posts": [
            ...         {"caption": "Graduation day! #SLIIT #Colombo", "tagged_location": "SLIIT Malabe"}
            ...     ],
            ...     "platform": "instagram"
            ... }
            >>> extractor.extract_from_profile_deep(profile)
            [
                {"type": "person_name", "value": "John Silva", "entity_label": "PERSON", ...},
                {"type": "organization", "value": "SLIIT", "entity_label": "ORG", ...},
                {"type": "location", "value": "Colombo", "entity_label": "GPE", ...}
            ]
        """
        pii_items = []
        platform = profile.get('platform', 'unknown')
        source_url = profile.get('profile_url', '')
        
        # Bio text is processed below (regex + NER) to extract individual
        # PII items.  We no longer emit the raw bio_content blob because it
        # often contains noisy page-chrome text and is not useful on its own.
        bio = profile.get('bio', '')
        
        # 0b. Include display name as PII
        name = profile.get('name') or profile.get('display_name')
        if name and len(name.strip()) > 1:
            pii_items.append({
                "type": "full_name",
                "value": name.strip(),
                "platform": platform,
                "source": "profile_name",
                "source_url": source_url,
                "context": "Display name shown on profile",
                "risk_level": "medium",
                "entity_label": "PERSON"
            })
        
        # 1. For Instagram: run structured bio extraction first (priority pass).
        #    This segments the bio line-by-line and categorises each piece into
        #    a specific PII type (education, workplace, location, email, phone,
        #    pronouns, interests, etc.) with much higher accuracy than generic
        #    regex/NER.  After this pass we skip the generic bio regex+NER step
        #    for Instagram to avoid noisy duplicate entity labels.
        bio_covered_by_structured = False
        if platform == 'instagram' and bio:
            structured_bio_pii = self._extract_instagram_bio_structured(profile)
            pii_items.extend(structured_bio_pii)
            bio_covered_by_structured = True

        # 1b. Generic bio extraction (regex + NER) — skipped for Instagram
        #     when the structured pass already ran above.
        if bio and not bio_covered_by_structured:
            # Clean the bio text to remove platform UI chrome before extraction
            clean_bio = self._clean_platform_noise(bio, platform)

            # Regex extraction (emails, phones, URLs, mentions, dates, hashtags)
            bio_pii = self._extract_from_text_with_context(
                text=clean_bio,
                source="bio",
                platform=platform,
                source_url=source_url
            )
            pii_items.extend(bio_pii)
            
            # NER extraction from cleaned bio (Phase 3)
            if self.ner_engine and len(clean_bio.strip()) > 5:
                bio_entities = self._extract_entities_as_pii(
                    text=clean_bio,
                    source="bio",
                    platform=platform,
                    source_url=source_url
                )
                pii_items.extend(bio_entities)
        
        # 1b. Extract from additional text content (text_blocks from collector)
        # NOTE: Only regex is run here — NER on raw page text produces too
        # much noise (navigation elements, footer text, language selectors
        # all get misclassified as ORG/PERSON entities).
        extra_text = profile.get('all_text_content', '')
        if platform != 'facebook' and extra_text and extra_text != bio:
            clean_extra = self._clean_platform_noise(extra_text, platform)
            if clean_extra.strip():
                extra_pii = self._extract_from_text_with_context(
                    text=clean_extra,
                    source="profile_content",
                    platform=platform,
                    source_url=source_url
                )
                pii_items.extend(extra_pii)
        
        # 2. Extract from posts (Phase 3 - uses Phase 2 data)
        posts = profile.get('posts', [])
        if posts:
            post_pii = self._extract_from_posts(posts, platform, source_url)
            pii_items.extend(post_pii)
        
        # 3. Extract from profile fields (existing)
        if profile.get('location'):
            val = profile['location'].strip()
            if not self._is_profile_field_noise(val, "location"):
                pii_items.append({
                    "type": "location",
                    "value": val,
                    "platform": platform,
                    "source": "profile_location",
                    "source_url": source_url,
                    "context": "Profile location field",
                    "risk_level": "medium",
                    "confidence": 0.9,
                })
        
        if profile.get('workplace'):
            val = profile['workplace'].strip()
            if len(val) <= 100 and not self._is_profile_field_noise(val, "workplace"):  # reject concatenated page text
                pii_items.append({
                    "type": "workplace",
                    "value": val,
                    "platform": platform,
                    "source": "profile_workplace",
                    "source_url": source_url,
                    "context": "Profile work field",
                    "risk_level": "low",
                    "entity_label": "ORG",
                    "confidence": 0.88,
                })
        
        if profile.get('education'):
            val = profile['education'].strip()
            if len(val) <= 100 and not self._is_profile_field_noise(val, "education"):  # reject concatenated page text
                pii_items.append({
                    "type": "education",
                    "value": val,
                    "platform": platform,
                    "source": "profile_education",
                    "source_url": source_url,
                    "context": "Profile education / school field",
                    "risk_level": "low",
                    "entity_label": "ORG",
                    "confidence": 0.88,
                })
        
        if profile.get('hometown'):
            val = profile['hometown'].strip()
            if len(val) <= 80 and not self._is_profile_field_noise(val, "hometown"):  # reject concatenated page text
                pii_items.append({
                    "type": "hometown",
                    "value": val,
                    "platform": platform,
                    "source": "profile_hometown",
                    "source_url": source_url,
                    "context": "Profile hometown field",
                    "risk_level": "medium",
                    "entity_label": "GPE",
                    "confidence": 0.9,
                })
        
        if profile.get('relationship_status'):
            val = profile['relationship_status'].strip()
            if len(val) <= 50 and not self._is_profile_field_noise(val, "relationship_status"):  # real relationship statuses are very short
                pii_items.append({
                    "type": "relationship_status",
                    "value": val,
                    "platform": platform,
                    "source": "profile_relationship",
                    "source_url": source_url,
                    "context": "Profile relationship status",
                    "risk_level": "medium",
                    "confidence": 0.86,
                })
        
        if profile.get('username'):
            pii_items.append({
                "type": "username",
                "value": profile['username'],
                "platform": platform,
                "source": "profile_username",
                "source_url": source_url,
                "context": "Profile username",
                "risk_level": "low",
                "confidence": 0.95,
            })
        
        # 4. Deduplicate while preserving context
        pii_items = self._deduplicate_pii(pii_items)
        
        return pii_items
    
    # =========================================================================
    # INSTAGRAM BIO STRUCTURED PII EXTRACTOR
    # =========================================================================

    # --- Keyword sets ---
    _BIO_EDU_KW = {
        "university", "faculty", "college", "school", "institute", "campus",
        "undergraduate", "postgraduate", "diploma", "bsc", "msc", "ba", "ma",
        "phd", "mba", "student", "alumnus", "alumna", "grad", "graduate",
        # Sri Lankan institutions
        "sliit", "uoc", "pera", "uom", "nsbm", "iit", "apiit", "nibm",
        "university of colombo", "university of moratuwa", "university of kelaniya",
        "university of peradeniya", "university of ruhuna", "university of jaffna",
        # Generic education words
        "studying", "studies at", "studied at", "degree", "major in",
    }
    _BIO_WORK_KW = {
        "works at", "work at", "working at", "employed at", "employed by",
        "founder", "co-founder", "owner", "ceo", "cto", "coo", "cfo",
        "director", "manager", "engineer", "developer", "programmer",
        "consultant", "analyst", "executive", "president", "vice president",
        "host at", "entrepreneur", "intern", "internship",
    }
    _BIO_JOB_TITLE_KW = {
        "doctor", "dr.", "dr ", "physician", "surgeon", "dentist", "nurse",
        "lawyer", "attorney", "advocate", "solicitor", "barrister",
        "architect", "accountant", "auditor",
        "teacher", "professor", "lecturer",
        "artist", "designer", "photographer", "videographer", "filmmaker",
        "journalist", "writer", "author", "blogger", "vlogger",
        "chef", "baker", "athlete", "coach", "trainer", "therapist",
        "model", "actor", "actress", "singer", "musician", "dancer",
        "software engineer", "data scientist", "product manager",
        "ui/ux", "full stack", "front end", "back end", "devops",
    }
    _BIO_LOC_KW = {
        "📍", "lives in", "live in", "living in", "based in",
        "based @", "located in", "location:", "city:", "hometown:",
        "colombo", "kandy", "galle", "jaffna", "negombo", "matara",
        "batticaloa", "trincomalee", "kurunegala", "ratnapura",
    }
    # «from» is a separate pattern — only valid when it STARTS the segment
    # e.g. "From Colombo" but NOT "photos and videos from Name"
    _BIO_LOC_FROM_RE = re.compile(r'^from\s+(\S.{1,60})$', re.IGNORECASE)
    # Work-style pattern requiring a role/title followed by "at <org>"
    # This avoids broad false positives from random phrases containing "at".
    _BIO_WORK_TITLE_AT_RE = re.compile(
        r'\b(?:engineer|developer|designer|manager|director|consultant|analyst|'
        r'founder|co-founder|owner|ceo|cto|coo|cfo|intern|teacher|lecturer|'
        r'doctor|lawyer|architect|student)\b.{0,30}\bat\s+[A-Za-z0-9&.,\'’\- ]{2,}',
        re.IGNORECASE
    )
    _BIO_RELN_KW = {
        "married", "single", "engaged", "divorced", "widowed", "taken",
        "in a relationship", "it's complicated", "partner", "couple",
        "husband", "wife", "spouse", "boyfriend", "girlfriend", "fiancé",
        "fiancée", "fiance", "fiancee",
    }
    _BIO_BIRTH_KW = {
        "birthday", "bday", "b-day", "dob", "date of birth", "born",
        "birth date",
    }
    _BIO_AGE_KW = {
        r"\b(\d{1,2})\s*(?:years?\s*old|yo|y\.o\.?)\b",
        r"\bage\s*:?\s*(\d{1,2})\b",
        r"\bborn\s+in\s+(\d{4})\b",
    }
    _BIO_PRONOUNS_KW = {
        r"\b(she\s*/\s*her(?:\s*/\s*hers?)?)\b",
        r"\b(he\s*/\s*him(?:\s*/\s*his)?)\b",
        r"\b(they\s*/\s*them(?:\s*/\s*theirs?)?)\b",
        r"\b(xe\s*/\s*xem)\b",
        r"\b(ze\s*/\s*zir)\b",
        r"\bpronouns?\s*:?\s*(.+)",
    }
    _BIO_GENDER_KW = {
        "male", "female", "non-binary", "nonbinary", "genderfluid",
        "genderqueer", "agender", "transgender", "trans man", "trans woman",
    }
    _BIO_RELIGION_KW = {
        "muslim", "islam", "islamic", "christian", "christianity", "catholic",
        "buddhist", "buddhism", "hindu", "hinduism", "jewish", "judaism",
        "sikh", "sikhism", "atheist", "agnostic",
        "alhamdulillah", "allahu akbar", "blessed", "god first", "faith",
        "church", "mosque", "temple", "kovil",
    }
    _BIO_POLITICAL_KW = {
        "activist", "politics", "political", "liberal", "conservative",
        "democrat", "republican", "socialist", "nationalist",
        "left wing", "right wing", "green party",
    }
    _BIO_NATIONALITY_KW = {
        "sri lankan", "sinhalese", "tamil", "burgher", "malay",
        "american", "british", "australian", "canadian", "indian",
        "pakistani", "bangladeshi", "chinese", "japanese", "korean",
        "german", "french", "italian", "spanish",
        r"\b[a-z]+\s*(?:citizen|national|expat|diaspora)\b",
    }
    _BIO_LANGUAGE_KW = {
        "speaks", "fluent in", "fluent", "bilingual", "trilingual",
        "multilingual", "sinhala", "tamil", "english", "french",
        "german", "japanese", "mandarin", "arabic", "hindi",
        "native speaker", "language:",
    }
    _BIO_INTEREST_KW = {
        "loves", "love", "fan of", "🎮", "gamer", "gaming",
        "📸", "photographer", "photography", "traveler", "travelling",
        "travel", "✈️", "🍕", "food", "foodie", "food lover", "coffee",
        "☕", "🎵", "music", "🎸", "musician", "🏋", "fitness",
        "gym", "workout", "yoga", "🧘", "reading", "books", "📚",
        "hiking", "cycling", "🚴", "sports", "football", "cricket",
        "🏏", "basketball", "swimming", "🏊", "art", "✏️",
        "drawing", "painting", "cooking", "baking", "fashion",
        "👗", "nature", "🌿", "movies", "🎬", "anime", "manga",
    }
    _BIO_NOISE = {
        "follow", "followers", "following", "message", "link in bio",
        "linkinbio", "swipe up", "dm for collab", "dm me", "new post",
        "official", "official account", "official page", "more",
        "see more", "load more", "click here", "tap here", "bio",
        "instagram", "facebook", "twitter", "linkedin", "social media",
    }

    def _bio_make_item(
        self,
        pii_type: str,
        value: str,
        platform: str,
        source_url: str,
        segment: str,
        risk_level: str,
        confidence: float = 0.80,
    ) -> Dict[str, Any]:
        """Build a structured bio PII item dict."""
        return {
            "type": pii_type,
            "value": value.strip(),
            "platform": platform,
            "source": "instagram_bio",
            "source_url": source_url,
            "context": f"From Instagram bio: {segment[:120]}",
            "risk_level": risk_level,
            "confidence": confidence,
        }

    def _extract_instagram_bio_structured(
        self,
        profile: Dict[str, Any],
    ) -> List[Dict[str, Any]]:
        """
        Structured Instagram bio PII extraction.

        Splits the bio into segments (newlines / bullets / pipes) and runs
        each through a priority-ordered detector chain, assigning the most
        specific PII category possible.  Segments that don't match any known
        category are emitted as ``other``.

        Returns items suitable for direct inclusion in ``pii_items`` –
        the caller is responsible for later deduplication.
        """
        raw_bio = (profile.get("bio") or "").strip()
        if not raw_bio:
            return []

        platform   = profile.get("platform", "instagram")
        source_url = profile.get("profile_url", "")

        # Layer 1: if raw bio is very long, it is likely a page-text dump.
        # Recover candidate bio from RAW text first (before noise-cleaning),
        # because cleaning removes markers like "posts", "more", "link icon"
        # that the rescue regex depends on.
        if len(raw_bio) > 300:
            rescued = self._rescue_instagram_bio(raw_bio)
            bio = rescued if rescued else raw_bio
        else:
            bio = raw_bio

        # Layer 2: clean language-picker / navigation / UI chrome.
        bio = self._clean_platform_noise(bio, "instagram").strip()
        if not bio:
            return []

        # Layer 3: if still huge after rescue + cleaning, drop as page chrome.
        if len(bio) > 300:
            return []

        result: List[Dict[str, Any]] = []
        seen: set = set()   # (type, normalised_value)

        def _add(pii_type: str, value: str, risk: str, conf: float = 0.80, seg: str = "") -> None:
            v = value.strip()
            if not v:
                return
            k = (pii_type, v.lower())
            if k in seen:
                return
            seen.add(k)
            result.append(self._bio_make_item(pii_type, v, platform, source_url, seg, risk, conf))

        # Split bio into segments on newlines, bullets, pipes, middle-dots
        raw_segments = re.split(r"[\n\r]+|[|•·]+", bio)
        segments: List[str] = []
        for s in raw_segments:
            s = s.strip().strip("-–— ").strip()
            if s:
                segments.append(s)

        for seg in segments:
            # ── Layer 3: per-segment length guard ─────────────────────────
            # Instagram bio lines are at most ~150 chars (platform limit).
            # Any segment longer than 250 chars survived noise-cleaning but is
            # still page chrome; skip it unconditionally.
            if len(seg) > 250:
                continue

            low = seg.lower()
            categorized = False

            # — skip pure noise lines —
            if (
                len(seg) < 2
                or re.fullmatch(r"[\d\W_]+", seg)
                or any(noise == low.strip() for noise in self._BIO_NOISE)
            ):
                continue

            # — reject Instagram/platform boilerplate segments —
            if re.search(
                r'see instagram photos and videos from'
                r'|\d[\d,]+\s+followers'
                r'|followers,?\s*\d[\d,]+\s+following'
                r'|[\d,.]+[kmb]\s*[,\s]+[\d,]+\s*[,\s]+[\d,]+'
                r'|^log in to instagram'
                r'|^sign up to see photos'
                r'|^create an account'
                r'|also from meta'
                r'|home\s+reels'
                r'|reels\s+reels'
                r'|notifications?\s+notifications?'
                r'|profile\s+settings'
                r'|profile\s+profile'
                r'|\u00a9\s*20\d\d\s+instagram'
                r'|contact uploading'
                r'|privacy\s+terms\s+locations'
                r'|instagram\s+lite'
                r'|meta\s+verified'
                r'|this account is private',
                low, flags=re.IGNORECASE
            ):
                continue

            # 1. EMAIL (highest specificity)
            for m in re.findall(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}", seg):
                _add("email", m, "critical", 0.98, seg)
                categorized = True

            # 2. PHONE (Sri Lankan + international)
            for m in re.findall(
                r"(?:\+94|0094)?(?:\s*\(0\))?\s*(?:7[0-9]|0[1-9])[0-9\s\-]{6,}[0-9]",
                seg,
            ):
                v = re.sub(r"[\s\-]", "", m)
                _add("phone", v, "critical", 0.92, seg)
                categorized = True
            # generic intl phone fallback
            for m in re.findall(r"\+\d{1,3}[\s\-]?\(?\d{1,4}\)?[\s\-]?\d{3,5}[\s\-]?\d{4,7}", seg):
                v = re.sub(r"[\s\-]", "", m)
                _add("phone", v, "critical", 0.88, seg)
                categorized = True

            # 3. URL / external link
            for m in re.findall(r"(?:https?://|www\.)[^\s<>\"']+", seg, flags=re.I):
                _add("external_url", m, "medium", 0.95, seg)
                categorized = True

            # 4. @mention → social_handle
            for m in re.findall(r"@([A-Za-z0-9_.]{2,30})", seg):
                _add("social_handle", f"@{m}", "low", 0.90, seg)
                categorized = True

            # 5. #hashtag
            hashtag_hit = False
            for m in re.findall(r"#([A-Za-z0-9_]{2,50})", seg):
                _add("hashtag", f"#{m}", "low", 0.90, seg)
                categorized = True
                hashtag_hit = True

            # 6. BIRTHDAY
            if any(k in low for k in self._BIO_BIRTH_KW):
                date_m = re.search(
                    r"(\d{1,2}[/\-.]\d{1,2}(?:[/\-.]\d{2,4})?|"
                    r"\d{1,2}\s+[A-Za-z]{3,9}(?:\s+\d{2,4})?|"
                    r"[A-Za-z]{3,9}\s+\d{1,2}(?:st|nd|rd|th)?(?:\s+\d{2,4})?)",
                    seg,
                )
                val = date_m.group(1) if date_m else seg
                _add("birthday", val, "high", 0.85, seg)
                categorized = True

            # 7. AGE
            age_found = False
            for pat in self._BIO_AGE_KW:
                m = re.search(pat, low, flags=re.I)
                if m:
                    _add("age", m.group(1), "medium", 0.82, seg)
                    age_found = True
                    categorized = True
            if age_found:
                pass  # already flagged

            # 8. PRONOUNS
            pronoun_found = False
            for pat in self._BIO_PRONOUNS_KW:
                m = re.search(pat, low, flags=re.I)
                if m:
                    _add("pronouns", m.group(1), "low", 0.88, seg)
                    pronoun_found = True
                    categorized = True

            # 9. GENDER
            if not pronoun_found:
                for kw in self._BIO_GENDER_KW:
                    if re.search(r"\b" + re.escape(kw) + r"\b", low):
                        _add("gender", seg, "low", 0.75, seg)
                        categorized = True
                        break

            # 10. EDUCATION
            if any(
                re.search(r"\b" + re.escape(kw) + r"\b", low) if " " not in kw
                else kw in low
                for kw in self._BIO_EDU_KW
            ):
                _add("education", seg, "high", 0.83, seg)
                categorized = True

            # 11. WORKPLACE
            # Use strict signals only; avoid broad "at" substring matching.
            work_hit = any(kw in low for kw in self._BIO_WORK_KW)
            if not work_hit and self._BIO_WORK_TITLE_AT_RE.search(seg):
                work_hit = True
            if work_hit:
                # strip leading verb phrase for cleaner value
                val = re.sub(
                    r"^(?:works?\s+at|working\s+at|employed\s+(?:at|by))\s*",
                    "", seg, flags=re.I,
                ).strip()
                _add("workplace", val or seg, "high", 0.83, seg)
                categorized = True

            # 12. JOB TITLE (only if not already categorized as workplace)
            if not categorized:
                for kw in self._BIO_JOB_TITLE_KW:
                    if kw in low:
                        _add("job_title", seg, "medium", 0.78, seg)
                        categorized = True
                        break

            # 13. LOCATION — keyword match or «from» at segment start
            loc_hit = False
            for kw in self._BIO_LOC_KW:
                if kw in low or kw in seg:
                    loc_hit = True
                    break
            if not loc_hit:
                _m = self._BIO_LOC_FROM_RE.match(seg)
                if _m:
                    loc_hit = True
            if loc_hit:
                val = re.sub(
                    r"^(?:📍|lives?\s+in|living\s+in|from\s+|based\s+in|based\s+@|"
                    r"located\s+in|location\s*:\s*|city\s*:\s*|hometown\s*:\s*)",
                    "", seg, flags=re.I,
                ).strip()
                _add("location", val or seg, "high", 0.82, seg)
                categorized = True

            # 14. RELATIONSHIP STATUS
            for kw in self._BIO_RELN_KW:
                if re.search(r"\b" + re.escape(kw) + r"\b", low):
                    _add("relationship_status", seg, "medium", 0.78, seg)
                    categorized = True
                    break

            # 15. RELIGIOUS VIEWS
            for kw in self._BIO_RELIGION_KW:
                if re.search(r"\b" + re.escape(kw) + r"\b", low):
                    _add("religious_views", seg, "medium", 0.75, seg)
                    categorized = True
                    break

            # 16. POLITICAL VIEWS
            for kw in self._BIO_POLITICAL_KW:
                if re.search(r"\b" + re.escape(kw) + r"\b", low):
                    _add("political_views", seg, "medium", 0.72, seg)
                    categorized = True
                    break

            # 17. NATIONALITY
            nat_found = False
            for kw in self._BIO_NATIONALITY_KW:
                pat = kw if kw.startswith(r"\b") else r"\b" + re.escape(kw) + r"\b"
                if re.search(pat, low, flags=re.I):
                    _add("nationality", seg, "medium", 0.76, seg)
                    nat_found = True
                    categorized = True
                    break

            # 18. LANGUAGE
            for kw in self._BIO_LANGUAGE_KW:
                if kw in low:
                    _add("language", seg, "low", 0.75, seg)
                    categorized = True
                    break

            # 19. INTERESTS / HOBBIES
            for kw in self._BIO_INTEREST_KW:
                if kw in seg or kw in low:
                    _add("interests", seg, "low", 0.70, seg)
                    categorized = True
                    break

            # 19b. Preserve residual plain text in mixed hashtag lines.
            # Example: "Let it go, it's a gift #happiness #peace" should emit
            # hashtags PLUS the plain sentence (as interests/other) instead of
            # losing that sentence entirely.
            if hashtag_hit:
                residual = seg
                residual = re.sub(r"#([A-Za-z0-9_]{2,50})", " ", residual)
                residual = re.sub(r"@([A-Za-z0-9_.]{2,30})", " ", residual)
                residual = re.sub(r"(?:https?://|www\.)[^\s<>\"']+", " ", residual, flags=re.I)
                residual = re.sub(r"[\u2600-\u27BF\U0001F300-\U0001FAFF]", " ", residual)
                residual = re.sub(r"\s+", " ", residual).strip(" -–—|•·,.;:")

                # Keep only meaningful residual phrases
                if len(residual) >= 8 and not re.fullmatch(r"[\d\W_]+", residual):
                    residual_low = residual.lower()
                    if not any(noise == residual_low for noise in self._BIO_NOISE):
                        # If residual looks like a hobby/interest phrase, map to interests.
                        if any(
                            kw in residual_low for kw in [
                                "love", "loves", "fan", "food", "travel", "music",
                                "fitness", "reading", "books", "photography", "art",
                                "coffee", "family", "introvert", "independent"
                            ]
                        ):
                            _add("interests", residual, "low", 0.72, seg)
                        else:
                            _add("other", residual, "low", 0.60, seg)

            # 20. FALLBACK → other (min 3 chars, not pure emoji/punctuation, not pure URL-like)
            if not categorized:
                stripped = re.sub(r"[^\w\s]", "", seg).strip()
                if len(stripped) >= 3 and not re.fullmatch(r"[^\w]+", seg):
                    _add("other", seg, "low", 0.55, seg)

        return result

    def _rescue_instagram_bio(self, page_text: str) -> str:
        """
        Attempt to recover the real profile bio from a large page-text dump
        that contains UI chrome mixed with the actual bio text.

        Instagram renders the bio between the follower/post counts and the
        'more' / 'link icon' / footer section.  We look for that window.
        Returns the extracted bio string, or empty string if not found.
        """
        # Pattern A: "145 posts 1,600 1,600 <bio text> ... more"
        m = re.search(
            r'\d[\d,]*\s+posts?\s+[\d,.]+\s+[\d,.]+\s+'   # stat block
            r'([\s\S]{3,300}?)'                              # the actual bio
            r'(?:\.{2,}\s*more|link\s+icon|this\s+account\s+is\s+private'
            r'|about\s+privacy|\u00a9\s*20\d\d)',           # end markers
            page_text, flags=re.IGNORECASE
        )
        if m:
            candidate = m.group(1).strip()
            candidate = self._clean_platform_noise(candidate, 'instagram').strip()
            if 3 <= len(candidate) <= 300:
                return candidate

        # Pattern B: bio appears after "username  Full Name"
        m2 = re.search(
            r'\b\w+\s+[A-Z][a-z]+(?:\s[A-Z][a-z]+)+\s+'
            r'([\s\S]{3,200}?)'
            r'(?:link\s+icon|this\s+account|\u00a9|about\s+privacy)',
            page_text, flags=re.IGNORECASE
        )
        if m2:
            candidate = m2.group(1).strip()
            candidate = self._clean_platform_noise(candidate, 'instagram').strip()
            if 3 <= len(candidate) <= 300:
                return candidate

        return ""

    def _extract_from_posts(
        self, 
        posts: List[Dict[str, Any]], 
        platform: str, 
        profile_url: str
    ) -> List[Dict[str, Any]]:
        """
        Phase 3: Extract PII from post content (Phase 2 data).
        
        Extracts from:
        - Post captions/text
        - Tagged locations
        - Hashtags (analyzed for PII patterns)
        - Mentions
        
        Args:
            posts: List of post dictionaries from Phase 2
            platform: Platform name
            profile_url: Profile URL for context
        
        Returns:
            List[Dict]: List of PII items extracted from posts
        """
        pii_items = []
        
        for post in posts:
            post_url = post.get('post_url', profile_url)
            
            # Extract from caption/text content
            caption = post.get('caption') or post.get('text_content', '')
            if caption:
                # Regex extraction
                caption_pii = self._extract_from_text_with_context(
                    text=caption,
                    source="post_caption",
                    platform=platform,
                    source_url=post_url,
                    post_date=post.get('date')
                )
                pii_items.extend(caption_pii)
                
                # NER extraction (Phase 3)
                if self.ner_engine:
                    caption_entities = self._extract_entities_as_pii(
                        text=caption,
                        source="post_caption",
                        platform=platform,
                        source_url=post_url,
                        post_date=post.get('date')
                    )
                    pii_items.extend(caption_entities)
            
            # Extract tagged location
            tagged_location = post.get('tagged_location')
            if tagged_location:
                pii_items.append({
                    "type": "location",
                    "value": tagged_location,
                    "platform": platform,
                    "source": "post_location",
                    "source_url": post_url,
                    "context": f"Tagged location in post",
                    "risk_level": "medium",
                    "entity_label": "GPE",
                    "post_date": post.get('date')
                })
            
            # Analyze hashtags for location/organization patterns
            hashtags = post.get('hashtags', [])
            if hashtags and self.ner_engine:
                hashtag_text = " ".join(f"#{tag}" for tag in hashtags)
                hashtag_entities = self._extract_entities_as_pii(
                    text=hashtag_text,
                    source="post_hashtags",
                    platform=platform,
                    source_url=post_url,
                    post_date=post.get('date')
                )
                pii_items.extend(hashtag_entities)
            
            # Extract mentions
            mentions = post.get('mentions', [])
            for mention in mentions:
                pii_items.append({
                    "type": "username",
                    "value": mention,
                    "platform": platform,
                    "source": "post_mention",
                    "source_url": post_url,
                    "context": f"Mentioned in post",
                    "risk_level": "low",
                    "post_date": post.get('date')
                })
        
        return pii_items
    
    def _extract_from_text_with_context(
        self,
        text: str,
        source: str,
        platform: str,
        source_url: str,
        post_date: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Extract PII from text using regex with context preservation.
        
        Args:
            text: Text to extract from
            source: Source of text (bio, post_caption, etc.)
            platform: Platform name
            source_url: URL of source
            post_date: Optional post date
        
        Returns:
            List[Dict]: List of PII items with context
        """
        pii_items = []
        
        # Extract emails
        emails = self.extract_emails(text)
        for email in emails:
            # Find context (surrounding text)
            context = self._get_context(text, email, window=50)
            item = {
                "type": "email",
                "value": email,
                "platform": platform,
                "source": source,
                "source_url": source_url,
                "context": context,
                "risk_level": "high"
            }
            if post_date:
                item["post_date"] = post_date
            pii_items.append(item)
        
        # Extract phones
        phones = self.extract_phones(text)
        for phone in phones:
            context = self._get_context(text, phone, window=50)
            item = {
                "type": "phone",
                "value": phone,
                "platform": platform,
                "source": source,
                "source_url": source_url,
                "context": context,
                "risk_level": "critical"
            }
            if post_date:
                item["post_date"] = post_date
            pii_items.append(item)
        
        # Extract URLs
        urls = self.extract_urls(text)
        for url in urls:
            # Skip platform boilerplate URLs (help pages, about pages, etc.)
            from app.osint.parsers.profile_parser import is_boilerplate_url
            if is_boilerplate_url(url):
                continue
            context = self._get_context(text, url, window=50)
            item = {
                "type": "url",
                "value": url,
                "platform": platform,
                "source": source,
                "source_url": source_url,
                "context": context,
                "risk_level": "low"
            }
            if post_date:
                item["post_date"] = post_date
            pii_items.append(item)
        
        # Extract @mentions / social handles
        mentions = self.extract_mentions(text)
        for mention in mentions:
            context = self._get_context(text, mention, window=50)
            item = {
                "type": "social_handle",
                "value": mention,
                "platform": platform,
                "source": source,
                "source_url": source_url,
                "context": context,
                "risk_level": "low"
            }
            if post_date:
                item["post_date"] = post_date
            pii_items.append(item)
        
        # Extract dates / birthdays / age
        for pattern in self.date_patterns:
            matches = pattern.findall(text)
            for match in matches:
                value = match.strip() if isinstance(match, str) else str(match).strip()
                if value:
                    # Determine if it's an age or a date
                    is_age = value.isdigit() and int(value) < 100
                    pii_type = "age" if is_age else "birthday"
                    risk = "high" if pii_type == "birthday" else "medium"
                    context = self._get_context(text, value, window=50)
                    item = {
                        "type": pii_type,
                        "value": value if not is_age else f"{value} years old",
                        "platform": platform,
                        "source": source,
                        "source_url": source_url,
                        "context": context,
                        "risk_level": risk
                    }
                    if post_date:
                        item["post_date"] = post_date
                    pii_items.append(item)
        
        # Extract hashtags (can reveal interests, affiliations, locations)
        hashtags = self.hashtag_pattern.findall(text)
        for hashtag in hashtags:
            item = {
                "type": "hashtag",
                "value": hashtag,
                "platform": platform,
                "source": source,
                "source_url": source_url,
                "context": f"Hashtag in {source}",
                "risk_level": "low"
            }
            if post_date:
                item["post_date"] = post_date
            pii_items.append(item)
        
        return pii_items
    
    # -----------------------------------------------------------------
    # Platform UI noise that should be stripped before NER / regex
    # -----------------------------------------------------------------
    _PLATFORM_NOISE_WORDS = {
        # Instagram chrome
        "home", "reels", "messages", "search", "explore", "notifications",
        "new post", "create", "profile", "settings", "more", "also from meta",
        "instagram lite", "threads", "meta ai", "meta verified",
        "contact uploading", "contact uploading & non-users",
        "non-users", "uploading", "verified", "chevron", "down chevron",
        "link icon", "privacy", "terms", "locations", "help", "api",
        "blog", "jobs", "about", "instagram", "meta", "from meta",
        "meta messages", "instagram from meta",
        "suggested for you", "suggested", "follow", "following", "followers",
        "share", "like", "likes", "comment", "comments", "save", "report",
        "embed", "cancel", "done", "close", "open", "posts",
        "accounts center", "info", "see more", "see less",
        "download", "app store", "google play",
        # Facebook chrome
        "facebook", "marketplace", "watch", "gaming", "news feed",
        "pages", "groups", "events", "friends", "memories",
        "saved", "messenger", "video", "log out", "log in",
        "sign up", "create new account", "see more",
        "meta platforms", "meta © 2026", "privacy policy",
        "cookie policy", "terms of service",
        "write something", "add bio", "edit profile",
        "people you may know", "poke",
        # LinkedIn chrome
        "linkedin", "my network", "messaging", "notifications",
        # Common footer / nav
        "© 2026", "© 2025", "copyright", "all rights reserved",
        # Boilerplate about-page text
        "about instagram", "about facebook",
        "report a problem", "activity log",
    }

    # Regex to match repeated words like "HomeHome" -> collapse to one
    _REPEATED_WORD_RE = re.compile(r'\b(\w{3,})\1+\b', re.IGNORECASE)

    # Language names that appear in the Instagram/Facebook language picker
    _LANGUAGE_PICKER_RE = re.compile(
        r'(?:Afrikaans|العربية|Čeština|Dansk|Deutsch|Ελληνικά|English|'
        r'Español|Suomi|Français|עברית|Bahasa|Italiano|日本語|한국어|'
        r'Melayu|Norsk|Nederlands|Polski|Português|Русский|Svenska|'
        r'ภาษาไทย|Filipino|Türkçe|中文|বাংলা|ગુજરાતી|हिन्दी|'
        r'Hrvatski|Magyar|ಕನ್ನಡ|മലയാളം|मराठी|नेपाली|ਪੰਜਾਬੀ|'
        r'සිංහල|Slovenčina|தமிழ்|తెలుగు|اردو|Tiếng Việt|'
        r'Български|Română|Српски|Українська|UK\))',
        re.IGNORECASE
    )

    def _clean_platform_noise(self, text: str, platform: str = '') -> str:
        """
        Remove platform UI chrome, navigation text, language pickers, and
        repeated navigation words from collected text before extraction.
        """
        if not text:
            return ''

        # 1. Remove language picker block
        cleaned = self._LANGUAGE_PICKER_RE.sub('', text)

        # 2. Collapse repeated words ("HomeHome" → "Home")
        cleaned = self._REPEATED_WORD_RE.sub(r'\1', cleaned)

        # 3. Remove known platform noise tokens (case-insensitive)
        for noise in sorted(self._PLATFORM_NOISE_WORDS, key=len, reverse=True):
            pattern = re.compile(re.escape(noise), re.IGNORECASE)
            cleaned = pattern.sub('', cleaned)

        # 4. Collapse excessive whitespace
        cleaned = re.sub(r'\s{2,}', ' ', cleaned).strip()

        return cleaned

    def _is_junk_entity(self, value: str, platform: str = '') -> bool:
        """
        Return True if a NER entity is platform UI noise, a language name,
        or too short / too long to be meaningful.
        """
        v = value.strip().lower()

        # Too short or too long
        if len(v) < 2 or len(v) > 120:
            return True

        # Single common English word that is noise
        if v in self._PLATFORM_NOISE_WORDS:
            return True

        # Contains clear nav-style repetition
        if self._REPEATED_WORD_RE.search(value):
            return True

        # Mostly non-Latin (language picker fragment)
        non_latin = sum(1 for c in v if ord(c) > 0x024F and not c.isspace())
        if len(v) > 3 and non_latin / len(v) > 0.5:
            return True

        # Known exact junk strings
        junk_exact = {
            "meta", "chevron", "down chevron", "link icon",
            "from meta", "meta messages", "instagram from meta",
            "instagram", "facebook", "linkedin", "threads",
            "reels", "stories", "messenger",
            "contact uploading & non-users meta verified",
            "contact uploading & non-users",
            "create create profile profile",
            # Common navigation / UI noise that NER sometimes tags as PERSON
            "log in", "sign up", "see more", "see less",
            "suggested for you", "follow", "following", "followers",
            "share", "like", "comment", "save", "report",
            "embed", "cancel", "done", "close", "open",
            "download", "app store", "google play",
            "suggested", "discover", "popular",
            "sponsored", "ad", "advertisement",
            "meta platforms", "meta ©",
        }
        if v in junk_exact:
            return True

        # Partial match for platform-name entities the NER confuses
        junk_partial = [
            'instagram', 'facebook', 'linkedin', 'twitter',
            'meta platform', 'google play', 'app store',
            'log in', 'sign up', 'cookie', 'privacy policy',
            'terms of', 'copyright', '© 20', 'all rights',
        ]
        for jp in junk_partial:
            if jp in v:
                return True

        # Contains "HomeHome", "ReelsReels" etc.
        if re.search(r'(Home|Reel|Message|Search|Explore|Create|Profile|Setting|Notification){2,}', value, re.IGNORECASE):
            return True

        # If the entity looks like a URL, it's junk for a PERSON/ORG entity
        if re.match(r'https?://', v) or re.match(r'www\.', v):
            return True

        return False

    def _extract_entities_as_pii(
        self,
        text: str,
        source: str,
        platform: str,
        source_url: str,
        post_date: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Phase 3: Extract named entities using NER and convert to PII format.
        Filters out platform UI noise entities.
        """
        if not self.ner_engine:
            return []
        
        pii_items = []
        
        try:
            entities = self.ner_engine.extract_entities(text)
            
            # Convert persons to PII
            for person in entities.get('persons', []):
                if self._is_junk_entity(person, platform):
                    continue
                context = self._get_context(text, person, window=50)
                item = {
                    "type": "person_name",
                    "value": person,
                    "platform": platform,
                    "source": source,
                    "source_url": source_url,
                    "context": context,
                    "risk_level": "medium",
                    "entity_label": "PERSON"
                }
                if post_date:
                    item["post_date"] = post_date
                pii_items.append(item)
            
            # Convert locations to PII
            for location in entities.get('locations', []):
                if self._is_junk_entity(location, platform):
                    continue
                context = self._get_context(text, location, window=50)
                item = {
                    "type": "location",
                    "value": location,
                    "platform": platform,
                    "source": source,
                    "source_url": source_url,
                    "context": context,
                    "risk_level": "medium",
                    "entity_label": "GPE"
                }
                if post_date:
                    item["post_date"] = post_date
                pii_items.append(item)
            
            # Convert organizations to PII
            for org in entities.get('organizations', []):
                if self._is_junk_entity(org, platform):
                    continue
                context = self._get_context(text, org, window=50)
                item = {
                    "type": "organization",
                    "value": org,
                    "platform": platform,
                    "source": source,
                    "source_url": source_url,
                    "context": context,
                    "risk_level": "low",
                    "entity_label": "ORG"
                }
                if post_date:
                    item["post_date"] = post_date
                pii_items.append(item)
        
        except Exception as e:
            # Log error but don't fail extraction
            print(f"NER extraction error: {e}")
        
        return pii_items
    
    def _get_context(self, text: str, value: str, window: int = 50) -> str:
        """
        Get surrounding context for an extracted value.
        
        Args:
            text: Full text
            value: Extracted value to find
            window: Number of characters before/after to include
        
        Returns:
            str: Context string
        """
        try:
            # Find the value in text (case-insensitive)
            idx = text.lower().find(value.lower())
            if idx == -1:
                return text[:100]  # Fallback to first 100 chars
            
            # Get surrounding context
            start = max(0, idx - window)
            end = min(len(text), idx + len(value) + window)
            context = text[start:end].strip()
            
            # Add ellipsis if truncated
            if start > 0:
                context = "..." + context
            if end < len(text):
                context = context + "..."
            
            return context
        except:
            return text[:100]  # Fallback
    
    def _deduplicate_pii(self, pii_items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Remove duplicate PII items while preserving the most informative ones.
        
        Args:
            pii_items: List of PII items
        
        Returns:
            List[Dict]: Deduplicated list
        """
        if not pii_items:
            return []

        def _canonical_type(item: Dict[str, Any]) -> str:
            pii_type = str(item.get('type', '')).lower()
            source = str(item.get('source', '')).lower()
            context = str(item.get('context', '')).lower()
            if pii_type == 'organization' and ('work' in source or 'work' in context):
                return 'workplace'
            return pii_type

        def _canonical_value(value: Any) -> str:
            text = str(value or '').strip().lower()
            text = re.sub(r'^(works?\s+at|working\s+at|stud(?:ied|ies|y)\s+(?:at\s+)?|went\s+to|from|lives?\s+in|current\s+city\s*:?|hometown\s*:?)\s+', '', text, flags=re.IGNORECASE)
            text = re.sub(r'\s+', ' ', text)
            return text.strip(' ,;|.-')
        
        # Create a dict to track unique items by (type, value, platform)
        seen = {}
        
        for item in pii_items:
            c_type = _canonical_type(item)
            c_value = _canonical_value(item.get('value', ''))
            key = (c_type, c_value, item['platform'])

            if c_type != item.get('type'):
                item = {**item, 'type': c_type}
            if c_value and c_value != str(item.get('value', '')).strip().lower():
                item = {**item, 'value': str(item.get('value', '')).strip()}
            
            if key not in seen:
                seen[key] = item
            else:
                # If duplicate, prefer the one with more context or from posts (newer data)
                existing = seen[key]
                if len(item.get('context', '')) > len(existing.get('context', '')):
                    seen[key] = item
                elif 'post_date' in item and 'post_date' not in existing:
                    seen[key] = item
        
        return list(seen.values())


# =============================================================================
# MODULE-LEVEL CONVENIENCE FUNCTIONS
# =============================================================================

# Create a default extractor instance for module-level usage
_default_extractor = PIIExtractor()


def extract_emails(text: str) -> List[str]:
    """Module-level convenience function for email extraction."""
    return _default_extractor.extract_emails(text)


def extract_phones(text: str) -> List[str]:
    """Module-level convenience function for phone extraction."""
    return _default_extractor.extract_phones(text)


def extract_all(text: str) -> Dict[str, Any]:
    """Module-level convenience function for all PII extraction."""
    return _default_extractor.extract_all(text)
