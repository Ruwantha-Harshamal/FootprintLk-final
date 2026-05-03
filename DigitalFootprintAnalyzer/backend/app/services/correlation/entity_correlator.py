# =============================================================================
# ENTITY CORRELATOR - PHASE 4
# =============================================================================
# Cross-platform entity correlation for PII items extracted via NER.
# Matches entities (persons, organizations, locations) across platforms,
# builds relationship graphs, and constructs timelines.
# =============================================================================

"""
Entity Correlator

This module implements Phase 4 of the Deep Profile Analysis specification.
It correlates entities extracted from multiple profiles across platforms to:

- Match same entities across different platforms
- Build entity relationship graphs
- Construct timelines from dated posts
- Detect patterns in entity mentions

Example:
    correlator = EntityCorrelator()
    result = correlator.correlate_entities(pii_items)
    print(result["correlations"]["cross_platform_matches"])
    print(result["timeline"])
    print(result["patterns"])
"""

from typing import List, Dict, Any, Optional, Tuple, Set
from collections import defaultdict, Counter
from datetime import datetime
import logging
from rapidfuzz import fuzz

logger = logging.getLogger(__name__)


# =============================================================================
# ENTITY CORRELATOR CLASS
# =============================================================================

class EntityCorrelator:
    """
    Correlates entities across platforms to identify patterns and relationships.
    
    This class processes PII items extracted by the PIIExtractor (Phase 3)
    and performs advanced correlation analysis including:
    - Cross-platform entity matching
    - Relationship graph construction
    - Timeline generation
    - Pattern detection
    """
    
    def __init__(self):
        """Initialize the EntityCorrelator."""
        # Minimum similarity score for entity matching (0-100)
        self.similarity_threshold = 85
        
        # Minimum occurrences for pattern detection
        self.pattern_threshold = 2
        
        logger.info("EntityCorrelator initialized")
    
    # =========================================================================
    # MAIN CORRELATION METHOD
    # =========================================================================
    
    def correlate_entities(self, pii_items: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Main entry point for entity correlation.
        
        Args:
            pii_items: List of PII items from PIIExtractor.extract_from_profile_deep()
        
        Returns:
            Dictionary containing:
            - correlations: Cross-platform matches and relationships
            - timeline: Chronological events
            - patterns: Detected patterns
            - entities: Aggregated entity statistics
        """
        logger.info(f"Starting entity correlation for {len(pii_items)} PII items")
        
        try:
            # Extract entities from PII items
            entities = self._extract_entities(pii_items)
            
            # Match entities across platforms
            cross_platform_matches = self.match_cross_platform(entities)
            
            # Build relationship graph
            relationships = self.build_relationship_graph(entities, pii_items)
            
            # Construct timeline
            timeline = self.construct_timeline(pii_items)
            
            # Detect patterns
            patterns = self.detect_patterns(entities)
            
            result = {
                "correlations": {
                    "cross_platform_matches": cross_platform_matches,
                    "entity_relationships": relationships
                },
                "timeline": timeline,
                "patterns": patterns,
                "entities": {
                    "persons": entities.get("persons", []),
                    "organizations": entities.get("organizations", []),
                    "locations": entities.get("locations", [])
                },
                "statistics": {
                    "total_entities": sum(len(v) for v in entities.values()),
                    "cross_platform_matches": len(cross_platform_matches),
                    "relationships": len(relationships),
                    "timeline_events": len(timeline),
                    "patterns_detected": sum(len(v) for v in patterns.values())
                }
            }
            
            logger.info(f"Entity correlation complete: {result['statistics']}")
            return result
            
        except Exception as e:
            logger.error(f"Error in entity correlation: {e}", exc_info=True)
            return self._empty_result()
    
    # =========================================================================
    # ENTITY EXTRACTION
    # =========================================================================
    
    def _extract_entities(self, pii_items: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
        """
        Extract and group entities by type from PII items.
        
        Args:
            pii_items: List of PII items
        
        Returns:
            Dictionary with entity types as keys and entity lists as values
        """
        entities = {
            "persons": [],
            "organizations": [],
            "locations": []
        }
        
        for item in pii_items:
            entity_type = item.get("type")
            value = item.get("value")
            platform = item.get("platform")
            
            if not value or not platform:
                continue
            
            entity_data = {
                "value": value,
                "platform": platform,
                "source": item.get("source"),
                "source_url": item.get("source_url"),
                "context": item.get("context"),
                "entity_label": item.get("entity_label"),
                "post_date": item.get("post_date"),
                "risk_level": item.get("risk_level")
            }
            
            # Map PII types to entity categories
            if entity_type == "person_name":
                entities["persons"].append(entity_data)
            elif entity_type == "organization":
                entities["organizations"].append(entity_data)
            elif entity_type == "location":
                entities["locations"].append(entity_data)
        
        return entities
    
    # =========================================================================
    # CROSS-PLATFORM MATCHING
    # =========================================================================
    
    def match_cross_platform(self, entities: Dict[str, List[Dict[str, Any]]]) -> List[Dict[str, Any]]:
        """
        Match same entities across different platforms.
        
        Args:
            entities: Dictionary of entities by type
        
        Returns:
            List of cross-platform matches with occurrence counts
        """
        matches = []
        
        for entity_type, entity_list in entities.items():
            if not entity_list:
                continue
            
            # Group by normalized value
            grouped = defaultdict(list)
            for entity in entity_list:
                normalized_value = entity["value"].lower().strip()
                grouped[normalized_value].append(entity)
            
            # Find matches across platforms
            for value, occurrences in grouped.items():
                if len(occurrences) < 2:
                    continue
                
                platforms = list(set(e["platform"] for e in occurrences))
                
                # Only include if present on multiple platforms
                if len(platforms) >= 2:
                    match = {
                        "entity": occurrences[0]["value"],  # Original case
                        "type": entity_type.rstrip("s"),  # Remove plural
                        "platforms": platforms,
                        "occurrences": len(occurrences),
                        "confidence": self._calculate_confidence(occurrences),
                        "contexts": [e.get("context", "") for e in occurrences if e.get("context")],
                        "first_seen": self._get_earliest_date(occurrences),
                        "last_seen": self._get_latest_date(occurrences)
                    }
                    matches.append(match)
        
        # Sort by occurrences (most common first)
        matches.sort(key=lambda x: x["occurrences"], reverse=True)
        
        logger.info(f"Found {len(matches)} cross-platform entity matches")
        return matches
    
    def _calculate_confidence(self, occurrences: List[Dict[str, Any]]) -> float:
        """Calculate confidence score for entity match."""
        # Higher confidence for:
        # - More platforms
        # - More occurrences
        # - Consistent contexts
        
        num_platforms = len(set(e["platform"] for e in occurrences))
        num_occurrences = len(occurrences)
        
        # Base confidence
        confidence = 0.7
        
        # Boost for multiple platforms
        if num_platforms >= 3:
            confidence += 0.2
        elif num_platforms == 2:
            confidence += 0.1
        
        # Boost for multiple occurrences
        if num_occurrences >= 5:
            confidence += 0.1
        
        return min(confidence, 1.0)
    
    def _get_earliest_date(self, occurrences: List[Dict[str, Any]]) -> Optional[str]:
        """Get earliest post date from occurrences."""
        dates = [e.get("post_date") for e in occurrences if e.get("post_date")]
        return min(dates) if dates else None
    
    def _get_latest_date(self, occurrences: List[Dict[str, Any]]) -> Optional[str]:
        """Get latest post date from occurrences."""
        dates = [e.get("post_date") for e in occurrences if e.get("post_date")]
        return max(dates) if dates else None
    
    # =========================================================================
    # RELATIONSHIP GRAPH BUILDING
    # =========================================================================
    
    def build_relationship_graph(
        self, 
        entities: Dict[str, List[Dict[str, Any]]],
        pii_items: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Build relationship graph between entities.
        
        Args:
            entities: Dictionary of entities by type
            pii_items: Original PII items with contexts
        
        Returns:
            List of relationship mappings
        """
        relationships = []
        
        # Extract subject (primary person) from usernames or most common person
        subject = self._identify_subject(pii_items, entities)
        if not subject:
            return relationships
        
        # Build relationships from entities
        subject_data = {
            "type": "person",
            "value": subject
        }
        
        subject_relationships = []
        
        # Relationships with organizations
        for org in entities.get("organizations", []):
            rel_type = self._infer_org_relationship(org)
            subject_relationships.append({
                "type": rel_type,
                "object": org["value"],
                "object_type": "organization",
                "confidence": 0.85,
                "evidence": [{
                    "platform": org["platform"],
                    "source": org.get("source"),
                    "context": org.get("context")
                }]
            })
        
        # Relationships with locations
        for loc in entities.get("locations", []):
            rel_type = "LIVES_IN" if loc.get("source") == "bio" else "VISITED"
            subject_relationships.append({
                "type": rel_type,
                "object": loc["value"],
                "object_type": "location",
                "confidence": 0.80 if rel_type == "LIVES_IN" else 0.60,
                "evidence": [{
                    "platform": loc["platform"],
                    "source": loc.get("source"),
                    "context": loc.get("context")
                }]
            })
        
        # Relationships with other persons
        for person in entities.get("persons", []):
            if person["value"].lower() != subject.lower():
                subject_relationships.append({
                    "type": "KNOWS",
                    "object": person["value"],
                    "object_type": "person",
                    "confidence": 0.75,
                    "evidence": [{
                        "platform": person["platform"],
                        "source": person.get("source"),
                        "context": person.get("context")
                    }]
                })
        
        if subject_relationships:
            relationships.append({
                "subject": subject_data,
                "relationships": subject_relationships
            })
        
        logger.info(f"Built relationship graph with {len(relationships)} subjects")
        return relationships
    
    def _identify_subject(
        self, 
        pii_items: List[Dict[str, Any]],
        entities: Dict[str, List[Dict[str, Any]]]
    ) -> Optional[str]:
        """Identify the primary subject (person) being analyzed."""
        # Try to get from username PII items
        usernames = [item.get("value") for item in pii_items if item.get("type") == "username"]
        if usernames:
            # Convert username to name format (e.g., "john_silva" -> "John Silva")
            username = usernames[0]
            return username.replace("_", " ").replace(".", " ").title()
        
        # Fallback: most common person name
        persons = entities.get("persons", [])
        if persons:
            person_counter = Counter(p["value"] for p in persons)
            most_common = person_counter.most_common(1)
            if most_common:
                return most_common[0][0]
        
        return None
    
    def _infer_org_relationship(self, org: Dict[str, Any]) -> str:
        """Infer relationship type with organization from context."""
        context = org.get("context", "").lower()
        source = org.get("source", "").lower()
        
        # Check context for relationship keywords
        if any(word in context for word in ["work", "employee", "engineer", "developer", "manager"]):
            return "WORKS_AT"
        elif any(word in context for word in ["student", "studying", "university", "college"]):
            return "STUDIES_AT"
        elif "bio" in source or "workplace" in source:
            return "WORKS_AT"
        elif "education" in source:
            return "STUDIES_AT"
        else:
            return "ASSOCIATED_WITH"
    
    # =========================================================================
    # TIMELINE CONSTRUCTION
    # =========================================================================
    
    def construct_timeline(self, pii_items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Construct chronological timeline from dated PII items.
        
        Args:
            pii_items: List of PII items with post_date fields
        
        Returns:
            List of timeline events sorted by date (newest first)
        """
        timeline = []
        
        # Group PII items by date and source_url (post)
        dated_items = [item for item in pii_items if item.get("post_date")]
        
        # Group by post
        posts = defaultdict(list)
        for item in dated_items:
            key = (item.get("post_date"), item.get("source_url"), item.get("platform"))
            posts[key].append(item)
        
        # Create timeline events
        for (date, url, platform), items in posts.items():
            # Extract entities from this post
            entities = [item.get("value") for item in items if item.get("value")]
            entity_types = list(set(item.get("type") for item in items))
            
            # Determine highest risk level
            risk_levels = ["low", "medium", "high", "critical"]
            risks = [item.get("risk_level", "low") for item in items]
            highest_risk = max(risks, key=lambda r: risk_levels.index(r) if r in risk_levels else 0)
            
            # Create event description
            description = self._generate_event_description(items)
            
            event = {
                "date": date,
                "platform": platform,
                "post_url": url,
                "description": description,
                "entities": entities,
                "entity_types": entity_types,
                "risk_level": highest_risk,
                "pii_count": len(items)
            }
            timeline.append(event)
        
        # Sort by date (newest first)
        timeline.sort(key=lambda x: x["date"], reverse=True)
        
        logger.info(f"Constructed timeline with {len(timeline)} events")
        return timeline
    
    def _generate_event_description(self, items: List[Dict[str, Any]]) -> str:
        """Generate human-readable description for timeline event."""
        source = items[0].get("source", "post")
        platform = items[0].get("platform", "platform")
        
        # Count entity types
        types_count = Counter(item.get("type") for item in items)
        
        # Build description
        parts = []
        if types_count.get("person_name"):
            parts.append(f"{types_count['person_name']} person(s)")
        if types_count.get("organization"):
            parts.append(f"{types_count['organization']} organization(s)")
        if types_count.get("location"):
            parts.append(f"{types_count['location']} location(s)")
        if types_count.get("email"):
            parts.append("email address")
        if types_count.get("phone"):
            parts.append("phone number")
        
        if parts:
            entities_str = ", ".join(parts)
            return f"Posted content mentioning {entities_str}"
        else:
            return "Posted content with PII"
    
    # =========================================================================
    # PATTERN DETECTION
    # =========================================================================
    
    def detect_patterns(self, entities: Dict[str, List[Dict[str, Any]]]) -> Dict[str, List[Dict[str, Any]]]:
        """
        Detect patterns in entity mentions.
        
        Args:
            entities: Dictionary of entities by type
        
        Returns:
            Dictionary with pattern types and detected patterns
        """
        patterns = {
            "frequent_locations": [],
            "common_contacts": [],
            "organizations": []
        }
        
        # Frequent locations
        location_counter = Counter(
            loc["value"] for loc in entities.get("locations", [])
        )
        for location, frequency in location_counter.most_common():
            if frequency >= self.pattern_threshold:
                platforms = list(set(
                    loc["platform"] 
                    for loc in entities.get("locations", []) 
                    if loc["value"] == location
                ))
                patterns["frequent_locations"].append({
                    "location": location,
                    "frequency": frequency,
                    "platforms": platforms,
                    "platform_count": len(platforms)
                })
        
        # Common contacts (persons)
        person_counter = Counter(
            person["value"] for person in entities.get("persons", [])
        )
        for person, frequency in person_counter.most_common():
            if frequency >= self.pattern_threshold:
                patterns["common_contacts"].append({
                    "name": person,
                    "co_occurrences": frequency
                })
        
        # Organizations
        org_counter = Counter(
            org["value"] for org in entities.get("organizations", [])
        )
        for org, frequency in org_counter.most_common():
            if frequency >= self.pattern_threshold:
                # Infer relationship
                org_items = [o for o in entities.get("organizations", []) if o["value"] == org]
                relationship = self._infer_org_relationship(org_items[0]) if org_items else "ASSOCIATED_WITH"
                
                patterns["organizations"].append({
                    "name": org,
                    "frequency": frequency,
                    "relationship": relationship.lower().replace("_", " ")
                })
        
        logger.info(f"Detected patterns: {sum(len(v) for v in patterns.values())} total")
        return patterns
    
    # =========================================================================
    # HELPER METHODS
    # =========================================================================
    
    def _empty_result(self) -> Dict[str, Any]:
        """Return empty result structure."""
        return {
            "correlations": {
                "cross_platform_matches": [],
                "entity_relationships": []
            },
            "timeline": [],
            "patterns": {
                "frequent_locations": [],
                "common_contacts": [],
                "organizations": []
            },
            "entities": {
                "persons": [],
                "organizations": [],
                "locations": []
            },
            "statistics": {
                "total_entities": 0,
                "cross_platform_matches": 0,
                "relationships": 0,
                "timeline_events": 0,
                "patterns_detected": 0
            }
        }
