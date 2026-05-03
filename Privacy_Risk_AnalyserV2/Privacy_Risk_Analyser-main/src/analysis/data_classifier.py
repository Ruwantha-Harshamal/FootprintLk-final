"""
Data Classification Module
Categorizes breach data by sensitivity level and data types
"""
from typing import Dict, List, Any, Set
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class SensitivityLevel(Enum):
    """Data sensitivity classification"""
    CRITICAL = "CRITICAL"  # Government IDs, medical, financial
    HIGH = "HIGH"          # Credentials, personal info
    MEDIUM = "MEDIUM"      # Contact info, demographics
    LOW = "LOW"            # Public info, metadata
    UNKNOWN = "UNKNOWN"    # Unable to classify


class DataType(Enum):
    """Types of data found in breaches"""
    FINANCIAL = "financial"           # Credit cards, bank info
    IDENTITY = "identity"              # SSN, passport, DL
    CREDENTIALS = "credentials"        # Passwords, tokens, keys
    CONTACT = "contact"                # Email, phone, address
    PERSONAL = "personal"              # Names, DOB, demographics
    TECHNICAL = "technical"            # IPs, hashes, system info
    MEDICAL = "medical"                # Health records
    BIOMETRIC = "biometric"            # Fingerprints, photos
    BEHAVIORAL = "behavioral"          # Browsing, purchases
    METADATA = "metadata"              # Timestamps, sources


class DataClassifier:
    """Classify breach data by sensitivity and type"""
    
    def __init__(self):
        """Initialize classification rules"""
        
        # PII type to data type mapping
        self.pii_to_datatype = {
            'credit_card': DataType.FINANCIAL,
            'bitcoin': DataType.FINANCIAL,
            'financial': DataType.FINANCIAL,
            
            'ssn': DataType.IDENTITY,
            'passport': DataType.IDENTITY,
            'drivers_license': DataType.IDENTITY,
            
            'password_hash': DataType.CREDENTIALS,
            'api_key': DataType.CREDENTIALS,
            'credentials_mention': DataType.CREDENTIALS,
            
            'email': DataType.CONTACT,
            'phone': DataType.CONTACT,
            'location': DataType.CONTACT,
            
            'person_name': DataType.PERSONAL,
            'date': DataType.PERSONAL,
            'organization': DataType.PERSONAL,
            
            'ipv4': DataType.TECHNICAL,
            'ipv6': DataType.TECHNICAL,
            'numeric_id': DataType.TECHNICAL,
        }
        
        # Data type to sensitivity mapping
        self.datatype_sensitivity = {
            DataType.IDENTITY: SensitivityLevel.CRITICAL,
            DataType.FINANCIAL: SensitivityLevel.CRITICAL,
            DataType.MEDICAL: SensitivityLevel.CRITICAL,
            DataType.BIOMETRIC: SensitivityLevel.CRITICAL,
            
            DataType.CREDENTIALS: SensitivityLevel.HIGH,
            DataType.PERSONAL: SensitivityLevel.HIGH,
            
            DataType.CONTACT: SensitivityLevel.MEDIUM,
            DataType.BEHAVIORAL: SensitivityLevel.MEDIUM,
            
            DataType.TECHNICAL: SensitivityLevel.LOW,
            DataType.METADATA: SensitivityLevel.LOW,
        }
        
        # Critical keywords that elevate sensitivity
        self.critical_keywords = [
            'medical', 'health', 'ssn', 'social security', 'passport',
            'credit card', 'bank account', 'routing number', 'cvv',
            'biometric', 'fingerprint', 'facial', 'dna'
        ]
        
        self.high_keywords = [
            'password', 'credential', 'authentication', 'token', 'api key',
            'private key', 'secret', 'hash', 'salt'
        ]
    
    def classify_pii_types(self, pii_types: List[str]) -> Set[DataType]:
        """
        Map PII types to data types
        
        Args:
            pii_types: List of PII type names
            
        Returns:
            Set of data types found
        """
        data_types = set()
        for pii_type in pii_types:
            if pii_type in self.pii_to_datatype:
                data_types.add(self.pii_to_datatype[pii_type])
        
        return data_types
    
    def determine_sensitivity(
        self,
        data_types: Set[DataType],
        text_content: str = "",
        pii_count: int = 0
    ) -> SensitivityLevel:
        """
        Determine overall sensitivity level
        
        Args:
            data_types: Set of data types found
            text_content: Raw text to check for keywords
            pii_count: Number of PII items found
            
        Returns:
            Overall sensitivity level
        """
        if not data_types:
            return SensitivityLevel.UNKNOWN
        
        # Check for critical keywords in text
        text_lower = text_content.lower() if text_content else ""
        has_critical_keyword = any(kw in text_lower for kw in self.critical_keywords)
        has_high_keyword = any(kw in text_lower for kw in self.high_keywords)
        
        # Get highest sensitivity from data types
        max_sensitivity = SensitivityLevel.LOW
        for data_type in data_types:
            sensitivity = self.datatype_sensitivity.get(data_type, SensitivityLevel.UNKNOWN)
            if sensitivity.value > max_sensitivity.value or sensitivity == SensitivityLevel.CRITICAL:
                max_sensitivity = sensitivity
        
        # Elevate based on keywords
        if has_critical_keyword:
            max_sensitivity = SensitivityLevel.CRITICAL
        elif has_high_keyword and max_sensitivity.value < SensitivityLevel.HIGH.value:
            max_sensitivity = SensitivityLevel.HIGH
        
        # Elevate based on volume
        if pii_count >= 50:
            if max_sensitivity == SensitivityLevel.MEDIUM:
                max_sensitivity = SensitivityLevel.HIGH
            elif max_sensitivity == SensitivityLevel.LOW:
                max_sensitivity = SensitivityLevel.MEDIUM
        
        return max_sensitivity
    
    def classify_breach(self, breach_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Classify a breach data item
        
        Args:
            breach_data: Breach data dictionary
            
        Returns:
            Classification results
        """
        # Extract PII information
        pii_types = breach_data.get('pii_types_found', [])
        pii_count = breach_data.get('pii_count', 0)
        
        # Get text content for keyword checking
        text_parts = []
        for key, value in breach_data.items():
            if isinstance(value, str):
                text_parts.append(value)
        text_content = ' '.join(text_parts)
        
        # Classify
        data_types = self.classify_pii_types(pii_types)
        sensitivity = self.determine_sensitivity(data_types, text_content, pii_count)
        
        return {
            'data_types': [dt.value for dt in data_types],
            'sensitivity_level': sensitivity.value,
            'data_type_count': len(data_types),
            'contains_financial': DataType.FINANCIAL in data_types,
            'contains_identity': DataType.IDENTITY in data_types,
            'contains_credentials': DataType.CREDENTIALS in data_types,
            'requires_immediate_action': sensitivity in [SensitivityLevel.CRITICAL, SensitivityLevel.HIGH],
        }
    
    def batch_classify(self, breach_items: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Classify multiple breach items and generate statistics
        
        Args:
            breach_items: List of breach data dictionaries
            
        Returns:
            Classification statistics
        """
        classifications = []
        sensitivity_counts = {level.value: 0 for level in SensitivityLevel}
        data_type_counts = {dt.value: 0 for dt in DataType}
        
        for item in breach_items:
            try:
                classification = self.classify_breach(item)
                classifications.append(classification)
                
                # Update counts
                sensitivity_counts[classification['sensitivity_level']] += 1
                for dt in classification['data_types']:
                    data_type_counts[dt] += 1
                    
            except Exception as e:
                logger.error(f"Classification failed: {e}")
                continue
        
        # Calculate statistics
        total = len(classifications)
        critical_high_count = (
            sensitivity_counts[SensitivityLevel.CRITICAL.value] +
            sensitivity_counts[SensitivityLevel.HIGH.value]
        )
        
        return {
            'total_items': total,
            'classifications': classifications,
            'sensitivity_distribution': sensitivity_counts,
            'data_type_distribution': {k: v for k, v in data_type_counts.items() if v > 0},
            'critical_high_percentage': (critical_high_count / total * 100) if total > 0 else 0,
            'requires_action_count': critical_high_count,
        }


def main():
    """Demo data classification"""
    classifier = DataClassifier()
    
    # Sample breach data
    sample_breaches = [
        {
            'source': 'test_breach_1',
            'pii_types_found': ['email', 'password_hash', 'person_name'],
            'pii_count': 15,
            'description': 'User database leak with credentials'
        },
        {
            'source': 'test_breach_2',
            'pii_types_found': ['ssn', 'credit_card', 'drivers_license'],
            'pii_count': 5,
            'description': 'Medical records breach with SSN and payment info'
        },
        {
            'source': 'test_breach_3',
            'pii_types_found': ['ipv4', 'location'],
            'pii_count': 3,
            'description': 'Server logs with IP addresses'
        },
    ]
    
    print("\n📊 Data Classification Demo\n")
    
    for breach in sample_breaches:
        print(f"🔍 Analyzing: {breach['source']}")
        classification = classifier.classify_breach(breach)
        print(f"   Sensitivity: {classification['sensitivity_level']}")
        print(f"   Data Types: {classification['data_types']}")
        print(f"   Action Required: {'✅ YES' if classification['requires_immediate_action'] else '❌ NO'}")
        print()
    
    # Batch statistics
    print("📈 Batch Statistics:")
    stats = classifier.batch_classify(sample_breaches)
    print(f"   Total Items: {stats['total_items']}")
    print(f"   Sensitivity Distribution: {stats['sensitivity_distribution']}")
    print(f"   Critical/High: {stats['critical_high_percentage']:.1f}%")
    print(f"   Data Types Found: {list(stats['data_type_distribution'].keys())}")


if __name__ == '__main__':
    main()
