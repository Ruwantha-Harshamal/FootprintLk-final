"""
PII Extraction Module using SpaCy NER and Regex Patterns
Detects: emails, phones, SSNs, credit cards, names, addresses, IP addresses
"""
import re
import spacy
from typing import Dict, List, Set, Any
from collections import defaultdict
import logging

logger = logging.getLogger(__name__)


class PIIExtractor:
    """Extract Personally Identifiable Information from text"""
    
    def __init__(self):
        """Initialize SpaCy model and regex patterns"""
        try:
            self.nlp = spacy.load('en_core_web_sm')
            logger.info("✅ SpaCy model loaded successfully")
        except OSError:
            logger.error("❌ SpaCy model not found. Run: python -m spacy download en_core_web_sm")
            raise
        
        # Regex patterns for various PII types
        self.patterns = {
            'email': re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'),
            'phone': re.compile(r'\b(?:\+?1[-.]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b'),
            'ssn': re.compile(r'\b\d{3}-\d{2}-\d{4}\b'),
            'credit_card': re.compile(r'\b(?:\d{4}[-\s]?){3}\d{4}\b'),
            'ipv4': re.compile(r'\b(?:\d{1,3}\.){3}\d{1,3}\b'),
            'ipv6': re.compile(r'\b(?:[0-9a-fA-F]{1,4}:){7}[0-9a-fA-F]{1,4}\b'),
            'passport': re.compile(r'\b[A-Z]{1,2}\d{6,9}\b'),
            'drivers_license': re.compile(r'\b[A-Z]{1,2}\d{5,8}\b'),
            'bitcoin': re.compile(r'\b[13][a-km-zA-HJ-NP-Z1-9]{25,34}\b'),
            'api_key': re.compile(r'\b[A-Za-z0-9_-]{20,}\b'),
            'password_hash': re.compile(r'\b[a-f0-9]{32,128}\b', re.IGNORECASE),
        }
        
        # Credential keywords
        self.credential_keywords = [
            'password', 'passwd', 'pwd', 'pass', 'secret', 'token', 'api_key',
            'api-key', 'apikey', 'auth', 'credential', 'username', 'login'
        ]
    
    def extract_pii(self, text: str) -> Dict[str, List[str]]:
        """
        Extract all PII from text
        
        Args:
            text: Input text to analyze
            
        Returns:
            Dictionary of PII types and found instances
        """
        if not text or not isinstance(text, str):
            return {}
        
        pii_data = defaultdict(set)
        
        # 1. Regex-based extraction
        for pii_type, pattern in self.patterns.items():
            matches = pattern.findall(text)
            if matches:
                pii_data[pii_type].update(matches)
        
        # 2. SpaCy NER extraction
        try:
            doc = self.nlp(text[:1000000])  # Limit to 1M chars for performance
            
            for ent in doc.ents:
                if ent.label_ == 'PERSON':
                    pii_data['person_name'].add(ent.text)
                elif ent.label_ == 'GPE':  # Geopolitical entity
                    pii_data['location'].add(ent.text)
                elif ent.label_ == 'ORG':
                    pii_data['organization'].add(ent.text)
                elif ent.label_ == 'DATE':
                    pii_data['date'].add(ent.text)
                elif ent.label_ == 'MONEY':
                    pii_data['financial'].add(ent.text)
                elif ent.label_ == 'CARDINAL':
                    # Could be account numbers, IDs
                    if len(ent.text) >= 8:  # Long numbers likely important
                        pii_data['numeric_id'].add(ent.text)
        except Exception as e:
            logger.warning(f"SpaCy NER failed: {e}")
        
        # 3. Credential detection
        text_lower = text.lower()
        for keyword in self.credential_keywords:
            if keyword in text_lower:
                pii_data['credentials_mention'].add(keyword)
        
        # Convert sets to sorted lists
        return {k: sorted(list(v)) for k, v in pii_data.items() if v}
    
    def extract_from_breach_data(self, breach_item: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract PII from breach data item
        
        Args:
            breach_item: Breach data dictionary
            
        Returns:
            Breach item enriched with extracted PII
        """
        text_fields = []
        
        # Collect all text fields from breach data
        if isinstance(breach_item, dict):
            for key, value in breach_item.items():
                if isinstance(value, str):
                    text_fields.append(value)
                elif isinstance(value, list):
                    text_fields.extend([str(v) for v in value if v])
        
        # Extract PII from combined text
        combined_text = ' '.join(text_fields)
        pii_found = self.extract_pii(combined_text)
        
        # Add PII to breach item
        result = breach_item.copy()
        result['extracted_pii'] = pii_found
        result['pii_types_found'] = list(pii_found.keys())
        result['pii_count'] = sum(len(v) for v in pii_found.values())
        
        return result
    
    def analyze_text(self, text: str) -> Dict[str, Any]:
        """
        Comprehensive PII analysis of text
        
        Args:
            text: Text to analyze
            
        Returns:
            Analysis results with PII counts and severity
        """
        pii = self.extract_pii(text)
        
        # Calculate severity score
        severity_weights = {
            'ssn': 10,
            'credit_card': 10,
            'password_hash': 8,
            'email': 7,
            'phone': 6,
            'passport': 9,
            'drivers_license': 7,
            'bitcoin': 6,
            'api_key': 8,
            'person_name': 5,
            'location': 3,
            'credentials_mention': 7,
            'ipv4': 4,
            'ipv6': 4,
            'financial': 6,
        }
        
        severity_score = 0
        for pii_type, items in pii.items():
            weight = severity_weights.get(pii_type, 1)
            severity_score += len(items) * weight
        
        # Determine risk level
        if severity_score >= 50:
            risk_level = 'CRITICAL'
        elif severity_score >= 25:
            risk_level = 'HIGH'
        elif severity_score >= 10:
            risk_level = 'MEDIUM'
        else:
            risk_level = 'LOW'
        
        return {
            'pii_found': pii,
            'total_pii_items': sum(len(v) for v in pii.values()),
            'pii_types_count': len(pii),
            'severity_score': severity_score,
            'risk_level': risk_level,
            'text_length': len(text),
        }
    
    def batch_extract(self, texts: List[str]) -> List[Dict[str, Any]]:
        """
        Extract PII from multiple texts
        
        Args:
            texts: List of text strings
            
        Returns:
            List of analysis results
        """
        results = []
        for i, text in enumerate(texts):
            try:
                result = self.analyze_text(text)
                result['index'] = i
                results.append(result)
            except Exception as e:
                logger.error(f"Failed to analyze text {i}: {e}")
                results.append({
                    'index': i,
                    'error': str(e),
                    'risk_level': 'UNKNOWN'
                })
        
        return results


def main():
    """Demo PII extraction"""
    extractor = PIIExtractor()
    
    # Test with sample data
    sample_texts = [
        "Contact John Doe at john.doe@email.com or 555-123-4567",
        "SSN: 123-45-6789, Credit Card: 4532-1234-5678-9010",
        "API Key: sk_live_1234567890abcdefghijklmnop, password hash: 5f4dcc3b5aa765d61d8327deb882cf99",
        "Database dump contains 10,000 user records from New York",
    ]
    
    print("\n🔍 PII Extraction Demo\n")
    for i, text in enumerate(sample_texts, 1):
        print(f"📄 Sample {i}: {text[:60]}...")
        result = extractor.analyze_text(text)
        print(f"   Risk Level: {result['risk_level']}")
        print(f"   PII Types: {list(result['pii_found'].keys())}")
        print(f"   Total Items: {result['total_pii_items']}")
        print(f"   Severity Score: {result['severity_score']}")
        print()


if __name__ == '__main__':
    main()
