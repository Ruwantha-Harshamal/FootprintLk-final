# =============================================================================
# IMPERSONATION DETECTOR SERVICE (Deep Scan)
# =============================================================================
# Detects potential impersonations based on similarity threshold (70%).
# Designed for Deep Scan OSINT analysis.
# =============================================================================

"""
Impersonation Detector Service

This module detects potential impersonation accounts by checking:
- Name/username similarity >= 70%
- Unverified accounts
- Suspicious patterns

Example Usage:
    detector = ImpersonationDetector()
    impersonations = detector.detect(
        original_query="John Doe",
        profiles=[...],
        threshold=0.70
    )
"""

from typing import Dict, List, Any
from difflib import SequenceMatcher
import logging

logger = logging.getLogger(__name__)


class ImpersonationDetector:
    """
    Detect potential impersonation accounts based on similarity threshold.
    
    Flags profiles with >= 70% similarity to original query.
    Excludes verified accounts.
    """
    
    def detect(
        self,
        original_query: str,
        profiles: List[Dict],
        threshold: float = 0.70
    ) -> List[Dict[str, Any]]:
        """
        Detect potential impersonations based on similarity.
        
        Flags profiles with ≥70% similarity to original query.
        Excludes verified accounts.
        
        Args:
            original_query: Original identifier searched
            profiles: List of found profiles
            threshold: Similarity threshold (default 0.70 = 70%)
        
        Returns:
            List of suspected impersonation profiles with metadata
        """
        impersonations = []
        
        for profile in profiles:
            # Skip verified accounts
            if profile.get('is_verified') or profile.get('verified'):
                continue
            
            # Calculate similarity scores
            name = profile.get('name', '') or profile.get('display_name', '')
            username = profile.get('username', '')
            
            name_similarity = self._calculate_similarity(
                original_query.lower(),
                name.lower()
            ) if name else 0.0
            
            username_similarity = self._calculate_similarity(
                original_query.lower(),
                username.lower()
            ) if username else 0.0
            
            # Use highest similarity score
            max_similarity = max(name_similarity, username_similarity)
            
            # Flag if ≥ threshold
            if max_similarity >= threshold:
                reasons = []
                
                if name_similarity >= threshold:
                    reasons.append(f"Name similarity: {int(name_similarity * 100)}%")
                if username_similarity >= threshold:
                    reasons.append(f"Username similarity: {int(username_similarity * 100)}%")
                if not profile.get('is_verified') and not profile.get('verified'):
                    reasons.append("Account is not verified")
                
                # Calculate risk level
                risk_level = self._calculate_risk_level(max_similarity)
                
                impersonations.append({
                    "name": name,
                    "username": username,
                    "platform": profile.get('platform'),
                    "profile_url": profile.get('profile_url'),
                    "profile_image": profile.get('profile_image'),
                    "similarity_score": int(max_similarity * 100),
                    "risk_level": risk_level,
                    "reasons": reasons
                })
        
        # Sort by similarity (highest first)
        impersonations.sort(key=lambda x: x['similarity_score'], reverse=True)
        
        return impersonations
    
    def _calculate_similarity(self, str1: str, str2: str) -> float:
        """
        Calculate Levenshtein similarity between two strings.
        
        Args:
            str1: First string
            str2: Second string
        
        Returns:
            Similarity ratio between 0.0 and 1.0
        """
        if not str1 or not str2:
            return 0.0
        
        return SequenceMatcher(None, str1, str2).ratio()
    
    def _calculate_risk_level(self, similarity: float) -> str:
        """
        Determine risk level based on similarity score.
        
        Args:
            similarity: Similarity score (0.0 to 1.0)
        
        Returns:
            Risk level: "critical", "high", "medium", or "low"
        """
        if similarity >= 0.90:
            return "critical"
        elif similarity >= 0.80:
            return "high"
        elif similarity >= 0.70:
            return "medium"
        else:
            return "low"


# =============================================================================
# MODULE-LEVEL CONVENIENCE FUNCTIONS
# =============================================================================

_default_detector = ImpersonationDetector()


def detect_impersonation(
    original_query: str,
    profiles: List[Dict],
    threshold: float = 0.70
) -> List[Dict[str, Any]]:
    """Module-level convenience function for impersonation detection."""
    return _default_detector.detect(original_query, profiles, threshold)
