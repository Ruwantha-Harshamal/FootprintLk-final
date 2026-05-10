# =============================================================================
# OSINT ORCHESTRATOR
# =============================================================================
# Main OSINT flow controller that coordinates all components.
# =============================================================================

"""
OSINT Orchestrator

Main controller that orchestrates the entire OSINT workflow:
1. Accept input identifier (username, email, name, phone)
2. Detect identifier type
3. Generate possible profile URLs
4. Collect data using Playwright collectors
5. Parse HTML data
6. Integrate with existing analysis modules (NER, PII, correlation, etc.)
7. Calculate risk scores
8. Return structured JSON output
"""

import asyncio
import logging
import os
import re
from typing import Dict, Any, List, Optional
from datetime import datetime

from app.osint.session_manager import SessionManager
from app.osint.collectors import (
    InstagramCollector,
    FacebookCollector,
    LinkedInCollector,
    TwitterCollector
)
from app.osint.parsers import (
    InstagramParser,
    FacebookParser,
    LinkedInParser,
    TwitterParser
)
from app.osint.discovery import IdentifierDetector, URLGenerator, SearchEngine

# Import existing services
from app.services.ner_engine import NEREngine
from app.services.pii_extractor import PIIExtractor
from app.services.username_analyzer import UsernameAnalyzer
from app.services.correlation import CrossPlatformCorrelator
from app.services.correlation.entity_correlator import EntityCorrelator  # Phase 4
from app.services.transliteration import transliterate
from app.services.impersonation_detector import ImpersonationDetector
from app.services.websocket.connection_manager import ConnectionManager  # Phase 5

logger = logging.getLogger(__name__)


# =============================================================================
# OSINT ORCHESTRATOR CLASS
# =============================================================================

class OSINTOrchestrator:
    """
    Orchestrates the complete OSINT data collection and analysis workflow.
    """
    
    # Platform to collector mapping
    COLLECTORS = {
        "instagram": InstagramCollector,
        "facebook": FacebookCollector,
        "linkedin": LinkedInCollector,
        "twitter": TwitterCollector
    }
    
    # Platform to parser mapping
    PARSERS = {
        "instagram": InstagramParser,
        "facebook": FacebookParser,
        "linkedin": LinkedInParser,
        "twitter": TwitterParser
    }
    
    def __init__(self, ws_manager: Optional[ConnectionManager] = None):
        """
        Initialize the orchestrator.
        
        Args:
            ws_manager: WebSocket connection manager (Phase 5, optional)
            
        Note: No caching - user data is never stored (privacy policy)
        """
        self.session_manager = SessionManager()
        self.identifier_detector = IdentifierDetector()
        self.url_generator = URLGenerator()
        self.search_engine = SearchEngine()
        
        # Initialize existing services
        self.ner_engine = NEREngine()
        self.pii_extractor = PIIExtractor()
        self.username_analyzer = UsernameAnalyzer()
        self.correlator = CrossPlatformCorrelator()
        self.impersonation_detector = ImpersonationDetector()
        self.entity_correlator = EntityCorrelator()  # Phase 4: Entity Correlation
        
        # Phase 5: Optimization (WebSocket only - no caching)
        self.ws_manager = ws_manager
    
    async def analyze(
        self,
        identifier: str,
        platforms: Optional[List[str]] = None,
        use_search: bool = False,
        max_results_per_platform: int = 3,
        scrape_posts: bool = False,
        max_posts: int = 20
    ) -> Dict[str, Any]:
        """
        Perform comprehensive OSINT analysis.
        
        Args:
            identifier: Input identifier (username, email, name, phone)
            platforms: List of platforms to check (None = all)
            use_search: Whether to use platform native search (True for Deep Scan)
            max_results_per_platform: Maximum profiles to collect per platform (Phase 1, default: 3)
            scrape_posts: Whether to scrape post content (Phase 2, default: False)
            max_posts: Maximum number of posts to scrape per profile (Phase 2, default: 20)
        
        Returns:
            Structured analysis results
        """
        start_time = datetime.now()
        
        # Step 1: Detect identifier type
        identifier_type = self.identifier_detector.detect(identifier)
        logger.info(f"Detected identifier type: {identifier_type} for '{identifier}'")
        
        # Step 2: Handle Sinhala transliteration
        original_identifier = identifier
        transliterated_identifier = None
        
        if identifier_type == "sinhala_name":
            logger.info(f"🇱🇰 Sinhala name detected: '{identifier}' - performing transliteration...")
            transliteration_results = transliterate(identifier)
            if transliteration_results:
                transliterated_identifier = transliteration_results[0]  # Use primary transliteration
                identifier = transliterated_identifier  # Use transliterated for search
                identifier_type = "name"  # Treat as regular name after transliteration
                logger.info(f"🇱🇰 Transliterated '{original_identifier}' → '{transliterated_identifier}'")
            else:
                logger.warning(f"Transliteration failed for '{identifier}', using original")
        
        # Step 3: Determine platforms
        if platforms is None:
            platforms = list(self.COLLECTORS.keys())
        
        # Step 4: Execute Deep Scan using platform native search
        if use_search:
            logger.info(f"🔍 Starting Deep Scan with native search for: {identifier}")
            return await self._deep_scan_with_search(
                identifier=identifier,
                original_identifier=original_identifier,
                transliterated_identifier=transliterated_identifier,
                identifier_type=identifier_type,
                platforms=platforms,
                start_time=start_time,
                max_results_per_platform=max_results_per_platform,
                scrape_posts=scrape_posts,
                max_posts=max_posts
            )
        
        # Original flow (URL-based collection)
        # Step 3: Extract username from identifier
        username = self._extract_username(identifier, identifier_type)
        
        # Step 3: Determine collection strategy
        if platforms is None:
            platforms = list(self.COLLECTORS.keys())
        
        # Check if identifier contains spaces (full name) - use search for these
        needs_search = ' ' in identifier.strip() or identifier_type == "name"
        
        profile_urls = {}
        search_platforms = []  # Platforms that should use search instead of direct URL
        
        for platform in platforms:
            try:
                # For names with spaces, certain platforms need search-based lookup
                if needs_search and platform in ["instagram"]:
                    # Mark for search-based collection
                    search_platforms.append(platform)
                    logger.info(f"[{platform}] Will use search for name-based lookup: '{identifier}'")
                else:
                    url = self.url_generator.generate_url(platform, username)
                    profile_urls[platform] = url
            except ValueError:
                logger.warning(f"Could not generate URL for {platform}")
        
        # Step 4: Collect data from platforms (parallel)
        collection_results = await self._collect_from_platforms(
            profile_urls, 
            search_platforms=search_platforms,
            search_identifier=identifier if needs_search else None
        )
        
        # Step 5: Parse collected HTML
        parsed_profiles = self._parse_profiles(collection_results)
        
        # Step 6: Integrate with existing analysis modules
        analyzed_profiles = await self._analyze_profiles(parsed_profiles, identifier, identifier_type)
        
        # Step 7: Cross-platform correlation
        correlation_results = self._correlate_profiles(analyzed_profiles)
        
        # Step 8: Calculate overall risk
        overall_risk = self._calculate_overall_risk(analyzed_profiles, correlation_results)
        
        # Step 9: Build final output
        result = {
            "input": original_identifier,  # Keep original Sinhala if applicable
            "original_identifier": original_identifier,
            "transliterated_identifier": transliterated_identifier,
            "identifier_type": identifier_type,
            "username": username,
            "timestamp": datetime.now().isoformat(),
            "profiles_found": analyzed_profiles,
            "correlation": correlation_results,
            "overall_risk": overall_risk,
            "processing_time_ms": (datetime.now() - start_time).total_seconds() * 1000
        }
        
        return result
    
    async def _deep_scan_with_search(
        self,
        identifier: str,
        original_identifier: str,
        transliterated_identifier: Optional[str],
        identifier_type: str,
        platforms: List[str],
        start_time: datetime,
        max_results_per_platform: int = 3,
        scrape_posts: bool = False,
        max_posts: int = 20
    ) -> Dict[str, Any]:
        """
        Perform Deep Scan using platform native search.
        
        Steps:
        1. Load authenticated sessions for each platform
        2. Initialize Playwright browsers with sessions
        3. Search each platform using native search (collect multiple profiles)
        4. Optionally scrape posts from each profile (Phase 2)
        5. Extract PII from search results and posts
        6. Detect impersonations (60% threshold)
        7. Return structured results
        
        Args:
            identifier: Identifier to search for (possibly transliterated)
            original_identifier: Original input identifier
            transliterated_identifier: Transliterated version if applicable
            identifier_type: Type of identifier
            platforms: List of platforms to search
            start_time: Scan start time
            max_results_per_platform: Maximum profiles to collect per platform (Phase 1, default: 3)
            scrape_posts: Whether to scrape post content (Phase 2, default: False)
            max_posts: Maximum number of posts to scrape per profile (Phase 2, default: 20)
        
        Returns:
            Structured Deep Scan results
        """
        all_profiles = []
        platform_results = {}
        
        # Generate unique scan ID for WebSocket tracking
        scan_id = f"DS-{abs(hash(identifier + str(start_time)))% (10 ** 8):08X}"
        
        # Phase 5: Send scan started notification
        if self.ws_manager:
            await self.ws_manager.send_scan_started(scan_id, platforms, identifier)
        
        # Phase 5: Parallel platform scanning
        async def scan_platform(platform: str):
            """Scan a single platform (for parallel execution)."""
            try:
                logger.info(f"🔍 Starting {platform} search for: {identifier}")
                
                # Phase 5: Notify WebSocket clients
                if self.ws_manager:
                    await self.ws_manager.send_platform_progress(
                        scan_id, platform, "searching", 0, f"Searching {platform}..."
                    )
                
                # Get collector for platform
                collector_class = self.COLLECTORS.get(platform)
                if not collector_class:
                    logger.warning(f"No collector available for {platform}")
                    return platform, {"success": False, "error": "No collector", "profiles": []}
                
                collector = collector_class(self.session_manager)
                
                # Initialize browser with authenticated session
                await collector.initialize_browser()
                
                # Perform platform native search with max_results and optional post scraping (Phase 2)
                search_result = await collector.search(
                    identifier, 
                    max_results=max_results_per_platform,
                    scrape_posts=scrape_posts,
                    max_posts=max_posts
                )
                
                # ── Profile enrichment ──────────────────────────────────
                # Search results contain only basic info (name, username,
                # profile_url).  Bio and other profile fields are usually
                # empty.  Visit each profile page, grab the full HTML, and
                # parse it so we get bio, location, workplace, education,
                # relationship status, external URLs, etc.
                # ────────────────────────────────────────────────────────
                if search_result.get('success'):
                    parser_class = self.PARSERS.get(platform)
                    for profile in search_result.get('profiles', []):
                        profile_url = profile.get('profile_url')
                        if not profile_url or not parser_class:
                            continue
                        try:
                            logger.info(f"🔎 [{platform}] Enriching profile: {profile_url}")
                            nav_ok = await collector.navigate_to_url(
                                profile_url, min_delay=2.0, max_delay=4.0
                            )
                            if not nav_ok:
                                continue
                            html = await collector.get_page_html()
                            if not html:
                                continue
                            parser = parser_class()
                            parsed = parser.parse(html)
                            # Merge parsed fields into the profile, keeping
                            # any values the search already provided.
                            for key, value in parsed.items():
                                if value and not profile.get(key):
                                    profile[key] = value
                            # Combine all collected text (bio + other fields)
                            # into a single block for thorough PII scanning.
                            text_parts = []
                            for field in ('bio', 'hometown', 'workplace',
                                          'education', 'relationship_status',
                                          'headline', 'job_title', 'location',
                                          'external_url'):
                                val = profile.get(field)
                                if val:
                                    text_parts.append(str(val))
                            if text_parts:
                                profile['all_text_content'] = '\n'.join(text_parts)
                            logger.info(
                                f"✅ [{platform}] Enriched profile: "
                                f"bio={'yes' if profile.get('bio') else 'no'} | "
                                f"location={profile.get('location')} | "
                                f"workplace={profile.get('workplace')}"
                            )
                        except Exception as enrich_err:
                            logger.warning(
                                f"⚠️  [{platform}] Profile enrichment failed for "
                                f"{profile_url}: {enrich_err}"
                            )
                
                # Close browser
                await collector.close_browser()
                
                if search_result.get('success'):
                    profiles = search_result.get('profiles', [])
                    logger.info(f"✅ {platform}: Found {len(profiles)} profiles")
                    
                    # Phase 5: Notify WebSocket clients
                    if self.ws_manager:
                        await self.ws_manager.send_platform_progress(
                            scan_id, platform, "complete", len(profiles),
                            f"{platform}: {len(profiles)} profiles found"
                        )
                else:
                    logger.warning(f"⚠️  {platform}: {search_result.get('error', 'No results')}")
                    if self.ws_manager:
                        await self.ws_manager.send_platform_progress(
                            scan_id, platform, "error", 0, search_result.get('error', 'No results')
                        )
                
                return platform, search_result
                    
            except Exception as e:
                logger.error(f"❌ Error searching {platform}: {e}")
                return platform, {
                    "success": False,
                    "error": str(e),
                    "profiles": []
                }
        
        # Execute all platform scans in parallel
        logger.info(f"🚀 Phase 5: Parallel scanning {len(platforms)} platform(s)")
        scan_tasks = [scan_platform(platform) for platform in platforms]
        scan_results = await asyncio.gather(*scan_tasks, return_exceptions=True)
        
        # Process results
        for result in scan_results:
            if isinstance(result, Exception):
                logger.error(f"Platform scan failed with exception: {result}")
                continue
            
            platform, search_result = result
            platform_results[platform] = search_result
            
            if search_result.get('success'):
                profiles = search_result.get('profiles', [])
                all_profiles.extend(profiles)
        
        # Extract PII from all profiles (Phase 3: Enhanced with NER)
        logger.info(f"📊 Extracting PII from {len(all_profiles)} profile(s)")
        if self.ws_manager:
            await self.ws_manager.send_pii_extraction_progress(scan_id, 0, len(all_profiles), 0)
        
        all_pii = []
        for idx, profile in enumerate(all_profiles, 1):
            # Use Phase 3 enhanced extraction if available
            if hasattr(self.pii_extractor, 'extract_from_profile_deep'):
                pii_items = self.pii_extractor.extract_from_profile_deep(profile)
            else:
                # Fallback to original method
                pii_items = self.pii_extractor.extract_from_profile(profile)
            
            # Also extract PII from extra profile fields the deep extractor
            # may not cover (education, hometown, relationship_status, etc.)
            platform = profile.get('platform', 'unknown')
            source_url = profile.get('profile_url', '')
            extra_fields = {
                "education": ("education", "Profile education field", "low"),
                "hometown": ("hometown", "Profile hometown", "medium"),
                "relationship_status": ("relationship_status", "Profile relationship status", "medium"),
                "headline": ("job_title", "Profile headline", "low"),
                "external_url": ("external_url", "Link in bio", "low"),
            }
            existing_values = {(p.get("type"), str(p.get("value", "")).lower()) for p in pii_items}
            from app.osint.parsers.profile_parser import is_boilerplate_url
            for field_key, (pii_type, context, risk) in extra_fields.items():
                value = profile.get(field_key)
                if value and (pii_type, str(value).lower()) not in existing_values:
                    # Skip boilerplate URLs
                    if pii_type == "url" and is_boilerplate_url(str(value)):
                        continue
                    pii_items.append({
                        "type": pii_type,
                        "value": str(value),
                        "platform": platform,
                        "source": f"profile_{field_key}",
                        "source_url": source_url,
                        "context": context,
                        "risk_level": risk
                    })
                    existing_values.add((pii_type, str(value).lower()))
            
            # Ensure every PII item has platform_name (for frontend grouping)
            for pii in pii_items:
                if not pii.get("platform_name"):
                    pii["platform_name"] = pii.get("platform", "unknown").capitalize()
            
            all_pii.extend(pii_items)
            
            # Update progress
            if self.ws_manager:
                await self.ws_manager.send_pii_extraction_progress(
                    scan_id, idx, len(all_profiles), len(all_pii)
                )
        
        # Phase 4: Entity Correlation
        logger.info("🔗 Phase 4: Correlating entities across platforms")
        if self.ws_manager:
            await self.ws_manager.send_entity_correlation_progress(scan_id, "correlating")
        
        entity_correlation = self.entity_correlator.correlate_entities(all_pii)
        
        if self.ws_manager:
            await self.ws_manager.send_entity_correlation_progress(scan_id, "complete")
        
        # Detect impersonations (60% threshold for better coverage)
        impersonations = self.impersonation_detector.detect(
            original_query=identifier,
            profiles=all_profiles,
            threshold=0.60
        )
        
        # Calculate overall risk
        risk_summary = self._calculate_risk_summary(all_pii)
        overall_risk = self._determine_overall_risk(risk_summary, impersonations)
        
        # Build final Deep Scan result
        result = {
            "input": original_identifier,
            "transliterated_identifier": transliterated_identifier,
            "identifier_type": identifier_type,
            "timestamp": datetime.now().isoformat(),
            "scan_id": scan_id,  # Phase 5: Include scan ID for WebSocket tracking
            
            # Main results
            "exposed_pii": all_pii,
            "possible_impersonations": impersonations,
            
            # Phase 4: Entity Correlation Results
            "correlations": entity_correlation.get("correlations", {}),
            "timeline": entity_correlation.get("timeline", []),
            "patterns": entity_correlation.get("patterns", {}),
            "entities": entity_correlation.get("entities", {}),
            
            # Metadata
            "platforms_scanned": platforms,
            "platform_results": platform_results,
            "total_profiles_found": len(all_profiles),
            "profiles_analyzed": len(all_profiles),
            "posts_analyzed": sum(len(p.get("posts", [])) for p in all_profiles),
            "processing_time_ms": (datetime.now() - start_time).total_seconds() * 1000,
            "scan_type": "deep",
            
            # Risk assessment
            "overall_risk": overall_risk,
            "risk_summary": risk_summary,
            
            # Statistics (Phase 4)
            "statistics": entity_correlation.get("statistics", {}),
            
            # Legacy field for backward compatibility
            "username": self._extract_username(identifier, identifier_type)
        }
        
        # Phase 5: Send scan complete notification
        if self.ws_manager:
            await self.ws_manager.send_scan_complete(scan_id, {
                "platforms": len(platforms),
                "profiles": len(all_profiles),
                "pii_items": len(all_pii),
                "risk_score": result.get("risk_score", 0),
                "risk_level": result.get("risk_level", "unknown")
            })
        
        return result
    
    async def _collect_from_platforms(
        self, 
        profile_urls: Dict[str, str],
        search_platforms: Optional[List[str]] = None,
        search_identifier: Optional[str] = None
    ) -> Dict[str, Dict[str, Any]]:
        """
        Collect data from multiple platforms in parallel.
        
        Args:
            profile_urls: Dict mapping platform to URL
            search_platforms: List of platforms to use search-based collection
            search_identifier: The original identifier for search-based lookups
        
        Returns:
            Dict mapping platform to collection results
        
        Raises:
            RuntimeError: If ALL platforms fail to collect data
        """
        tasks = []
        platform_names = []
        
        search_platforms = search_platforms or []
        
        # Add URL-based collection tasks
        for platform, url in profile_urls.items():
            collector_class = self.COLLECTORS.get(platform)
            if collector_class:
                tasks.append(self._collect_from_platform(platform, url, collector_class))
                platform_names.append(platform)
        
        # Add search-based collection tasks
        for platform in search_platforms:
            collector_class = self.COLLECTORS.get(platform)
            if collector_class and search_identifier:
                tasks.append(self._collect_via_search(platform, search_identifier, collector_class))
                platform_names.append(platform)
        
        # Run collections in parallel
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Map results to platforms
        collection_results = {}
        successful_collections = 0
        browser_init_failures = 0
        
        for platform, result in zip(platform_names, results):
            if isinstance(result, RuntimeError):
                # Browser initialization failed
                logger.error(f"❌ [{platform}] Browser initialization failed: {result}")
                collection_results[platform] = {
                    "success": False,
                    "error": str(result),
                    "error_type": "browser_init_failure"
                }
                browser_init_failures += 1
                
            elif isinstance(result, Exception):
                logger.error(f"❌ [{platform}] Collection error: {result}")
                collection_results[platform] = {
                    "success": False,
                    "error": str(result),
                    "error_type": type(result).__name__
                }
                
            else:
                collection_results[platform] = result
                if result.get("success"):
                    successful_collections += 1
        
        # If ALL platforms failed due to browser issues, raise error
        if browser_init_failures == len(platform_names):
            raise RuntimeError(
                "All platform data collection failed due to browser initialization errors.\n"
                "This is likely due to Playwright not being properly installed or Python 3.13 compatibility issues.\n\n"
                "Solutions:\n"
                "  1. Run 'playwright install chromium'\n"
                "  2. Use Python 3.11.x or 3.12.x instead of Python 3.13\n"
                "  3. Check logs for detailed error messages"
            )
        
        # If no platforms succeeded, log warning
        if successful_collections == 0:
            logger.warning(
                f"⚠️  No platforms collected data successfully. "
                f"Failures: {len(platform_names)}, Browser init failures: {browser_init_failures}"
            )
        else:
            logger.info(f"✅ Successfully collected data from {successful_collections}/{len(platform_names)} platforms")
        
        return collection_results
    
    async def _collect_from_platform(
        self,
        platform: str,
        url: str,
        collector_class: type
    ) -> Dict[str, Any]:
        """
        Collect data from a single platform.
        
        Args:
            platform: Platform name
            url: Profile URL
            collector_class: Collector class to use
        
        Returns:
            Collection result
        
        Raises:
            RuntimeError: If browser initialization fails (propagated to caller)
        """
        collector = collector_class(self.session_manager)
        
        try:
            logger.info(f"[{platform}] Starting data collection from {url}")
            await collector.initialize_browser()
            result = await collector.collect_with_retry(url)
            
            if not result.get("success"):
                logger.warning(f"[{platform}] Collection failed: {result.get('error')}")
            else:
                logger.info(f"✅ [{platform}] Data collected successfully")
            
            return result
            
        except RuntimeError as e:
            # Browser initialization failed - propagate to caller for fail-fast handling
            logger.error(f"❌ [{platform}] CRITICAL: {e}")
            raise
            
        except Exception as e:
            logger.error(f"❌ [{platform}] Collection error: {e}")
            return {
                "success": False,
                "platform": platform,
                "url": url,
                "error": str(e),
                "error_type": type(e).__name__
            }
            
        finally:
            await collector.close_browser()
    
    async def _collect_via_search(
        self,
        platform: str,
        identifier: str,
        collector_class: type
    ) -> Dict[str, Any]:
        """
        Collect data from a platform using search functionality.
        
        This is used when the identifier is a full name with spaces,
        where direct URL navigation would fail.
        
        Args:
            platform: Platform name
            identifier: Full name or search term
            collector_class: Collector class to use
        
        Returns:
            Collection result
        
        Raises:
            RuntimeError: If browser initialization fails
        """
        collector = collector_class(self.session_manager)
        
        try:
            logger.info(f"[{platform}] Starting SEARCH-based collection for '{identifier}'")
            await collector.initialize_browser()
            
            # Use search_and_collect if available
            if hasattr(collector, 'search_and_collect'):
                result = await collector.search_and_collect(identifier)
                
                if result.get("success"):
                    logger.info(f"✅ [{platform}] Search found and collected profile")
                else:
                    logger.warning(f"[{platform}] Search-based collection failed: {result.get('error')}")
                
                return result
            else:
                logger.warning(f"[{platform}] Collector does not support search_and_collect")
                return {
                    "success": False,
                    "platform": platform,
                    "error": "Search not supported for this platform",
                    "input_identifier": identifier
                }
            
        except RuntimeError as e:
            logger.error(f"❌ [{platform}] CRITICAL: {e}")
            raise
            
        except Exception as e:
            logger.error(f"❌ [{platform}] Search collection error: {e}")
            return {
                "success": False,
                "platform": platform,
                "error": str(e),
                "error_type": type(e).__name__,
                "input_identifier": identifier
            }
            
        finally:
            await collector.close_browser()
    
    def _parse_profiles(self, collection_results: Dict[str, Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Parse collected HTML data.
        
        Args:
            collection_results: Collection results from platforms
        
        Returns:
            List of parsed profile data
        """
        parsed_profiles = []
        
        for platform, result in collection_results.items():
            if not result.get("success") or not result.get("html"):
                continue
            
            parser_class = self.PARSERS.get(platform)
            if not parser_class:
                continue
            
            try:
                parser = parser_class()
                parsed_data = parser.parse(result["html"])
                parsed_data["url"] = result.get("url")
                parsed_data["collection_success"] = True
                parsed_profiles.append(parsed_data)
            except Exception as e:
                logger.error(f"Error parsing {platform} profile: {e}")
        
        return parsed_profiles
    
    async def _analyze_profiles(
        self,
        profiles: List[Dict[str, Any]],
        original_identifier: str,
        identifier_type: str
    ) -> List[Dict[str, Any]]:
        """
        Analyze profiles with existing services.
        
        Args:
            profiles: Parsed profile data
            original_identifier: Original input identifier
            identifier_type: Type of identifier
        
        Returns:
            Profiles with analysis data
        """
        analyzed_profiles = []
        
        for profile in profiles:
            try:
                # Extract PII from bio and text
                bio_text = profile.get("bio") or ""
                pii_data = self.pii_extractor.extract_all(bio_text)
                
                # Also check for URLs in bio
                if profile.get("urls"):
                    if "urls" not in pii_data:
                        pii_data["urls"] = []
                    from app.osint.parsers.profile_parser import is_boilerplate_url
                    filtered = [u for u in profile.get("urls", []) if not is_boilerplate_url(u)]
                    pii_data["urls"].extend(filtered)
                    # Deduplicate
                    pii_data["urls"] = list(set(pii_data["urls"]))
                
                # Extract email/phone from bio if present (additional patterns)
                if bio_text:
                    # Email pattern - comprehensive (fixed character class)
                    emails = re.findall(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b', bio_text)
                    if emails:
                        if "emails" not in pii_data:
                            pii_data["emails"] = []
                        pii_data["emails"].extend(emails)
                        pii_data["emails"] = list(set(pii_data["emails"]))
                    
                    # Phone pattern (international) - more specific to avoid false positives
                    # Matches: +1-555-123-4567, (555) 123-4567, +44 20 1234 5678
                    # Requires phone-like formatting (parentheses, hyphens, or plus signs)
                    phone_pattern = r'(?:\+\d{1,3}[\s\-\.]?)?\(?\d{2,4}\)?[\s\-\.]?\d{3,4}[\s\-\.]?\d{3,4}'
                    potential_phones = re.findall(phone_pattern, bio_text)
                    if potential_phones:
                        if "phones" not in pii_data:
                            pii_data["phones"] = []
                        # Clean and validate phone numbers (must have at least 10 digits)
                        for phone in potential_phones:
                            digits = re.sub(r'[^\d]', '', phone)
                            if len(digits) >= 10:
                                pii_data["phones"].append(phone.strip())
                        pii_data["phones"] = list(set(pii_data["phones"]))
                
                # Run NER on bio and name
                combined_text = f"{profile.get('name', '')} {bio_text}"
                ner_data = self.ner_engine.extract_entities(combined_text)
                
                # Calculate username similarity
                profile_username = profile.get("username") or ""
                username_similarity = self._calculate_similarity(
                    original_identifier.lower(),
                    profile_username.lower()
                )
                
                # Calculate bio similarity
                bio_similarity = self._calculate_bio_similarity(
                    original_identifier,
                    bio_text,
                    identifier_type
                )
                
                # Calculate PII exposure score
                pii_exposure_score = self._calculate_pii_exposure(pii_data)
                
                # Calculate impersonation score
                impersonation_score = self._calculate_impersonation_score(
                    username_similarity,
                    bio_similarity,
                    pii_exposure_score
                )
                
                # Add analysis to profile
                profile["pii"] = pii_data
                profile["ner_entities"] = ner_data
                profile["analysis"] = {
                    "username_similarity": username_similarity,
                    "bio_similarity": bio_similarity,
                    "pii_exposure_score": pii_exposure_score,
                    "timeline_risk": self._assess_timeline_risk(profile),
                    "impersonation_score": impersonation_score
                }
                
                analyzed_profiles.append(profile)
                
            except Exception as e:
                logger.error(f"Error analyzing profile: {e}")
                analyzed_profiles.append(profile)
        
        return analyzed_profiles
    
    def _correlate_profiles(self, profiles: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Perform cross-platform correlation.
        
        Args:
            profiles: Analyzed profiles
        
        Returns:
            Correlation results
        """
        if len(profiles) < 2:
            return {
                "correlated": False,
                "reason": "Not enough profiles for correlation"
            }
        
        try:
            # Convert to format expected by correlator
            profiles_for_correlation = []
            for p in profiles:
                profiles_for_correlation.append({
                    "source": p.get("platform"),
                    "username": p.get("username"),
                    "name": p.get("name"),
                    "bio": p.get("bio"),
                    "location": p.get("location"),
                    "job_title": p.get("job_title")
                })
            
            result = self.correlator.correlate(profiles_for_correlation)
            return {
                "correlated": True,
                "overlaps": result.overlaps,
                "contradictions": result.contradictions,
                "impersonation_score": result.impersonation_score,
                "impersonation_level": result.impersonation_level,
                "flags": result.flags
            }
            
        except Exception as e:
            logger.error(f"Error in correlation: {e}")
            return {
                "correlated": False,
                "error": str(e)
            }
    
    def _calculate_overall_risk(
        self,
        profiles: List[Dict[str, Any]],
        correlation: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Calculate overall risk assessment.
        
        Args:
            profiles: Analyzed profiles
            correlation: Correlation results
        
        Returns:
            Overall risk assessment
        """
        if not profiles:
            return {
                "exposure": "Low",
                "impersonation": "Unknown",
                "score": 0
            }
        
        # Calculate average PII exposure
        avg_pii_exposure = sum(
            p.get("analysis", {}).get("pii_exposure_score", 0)
            for p in profiles
        ) / len(profiles)
        
        # Calculate average impersonation score
        avg_impersonation = sum(
            p.get("analysis", {}).get("impersonation_score", 0)
            for p in profiles
        ) / len(profiles)
        
        # Determine exposure level
        if avg_pii_exposure >= 70:
            exposure_level = "High"
        elif avg_pii_exposure >= 40:
            exposure_level = "Medium"
        else:
            exposure_level = "Low"
        
        # Determine impersonation level
        if avg_impersonation >= 70:
            impersonation_level = "High"
        elif avg_impersonation >= 40:
            impersonation_level = "Medium"
        else:
            impersonation_level = "Low"
        
        # Use correlation impersonation level if available
        if correlation.get("correlated"):
            impersonation_level = correlation.get("impersonation_level", impersonation_level).capitalize()
        
        return {
            "exposure": exposure_level,
            "impersonation": impersonation_level,
            "score": int((avg_pii_exposure + avg_impersonation) / 2),
            "profiles_analyzed": len(profiles)
        }
    
    def _extract_username(self, identifier: str, identifier_type: str) -> str:
        """Extract username from identifier based on type."""
        if identifier_type == "email":
            return identifier.split('@')[0]
        elif identifier_type == "name":
            # For names, use the full name for searching (keep spaces)
            # Platforms will handle name-to-username matching
            return identifier.strip()
        else:
            return identifier.lstrip('@').strip()
    
    def _calculate_similarity(self, str1: str, str2: str) -> int:
        """Calculate simple similarity score (0-100)."""
        if not str1 or not str2:
            return 0
        
        # Exact match
        if str1 == str2:
            return 100
        
        # Substring match
        if str1 in str2 or str2 in str1:
            return 75
        
        # Calculate character overlap
        set1 = set(str1)
        set2 = set(str2)
        overlap = len(set1 & set2)
        total = len(set1 | set2)
        
        return int((overlap / total) * 50) if total > 0 else 0
    
    def _calculate_bio_similarity(self, identifier: str, bio: str, identifier_type: str) -> int:
        """Calculate bio similarity score."""
        if not bio:
            return 0
        
        bio_lower = bio.lower()
        
        # Check if identifier appears in bio
        if identifier.lower() in bio_lower:
            return 100
        
        # For names, check individual parts
        if identifier_type == "name":
            parts = identifier.lower().split()
            matches = sum(1 for part in parts if part in bio_lower)
            if matches > 0:
                return int((matches / len(parts)) * 100)
        
        return 0
    
    def _calculate_pii_exposure(self, pii_data: Dict[str, List]) -> int:
        """Calculate PII exposure score based on found PII."""
        score = 0
        
        # Weight different PII types
        if pii_data.get("emails"):
            score += len(pii_data["emails"]) * 20
        if pii_data.get("phones"):
            score += len(pii_data["phones"]) * 25
        if pii_data.get("urls"):
            score += len(pii_data["urls"]) * 5
        if pii_data.get("mentions"):
            score += len(pii_data["mentions"]) * 3
        
        return min(score, 100)
    
    def _calculate_impersonation_score(
        self,
        username_sim: int,
        bio_sim: int,
        pii_exposure: int
    ) -> int:
        """Calculate impersonation risk score."""
        # Weighted average
        score = (username_sim * 0.4 + bio_sim * 0.3 + pii_exposure * 0.3)
        return int(score)
    
    def _assess_timeline_risk(self, profile: Dict[str, Any]) -> str:
        """
        Assess timeline/posting risk level.
        
        Note: This is a placeholder stub. Full implementation would require
        analyzing post frequency, content types, and engagement patterns.
        """
        # TODO: Implement timeline analysis based on:
        # - Post frequency
        # - Content sensitivity
        # - Engagement patterns
        # - Temporal patterns
        return "medium"
    
    def _determine_pii_risk_level(self, pii_type: str) -> str:
        """
        Determine risk level for a PII type.
        
        Args:
            pii_type: Type of PII (email, phone, name, etc.)
        
        Returns:
            Risk level: critical, high, medium, or low
        """
        pii_type_lower = pii_type.lower()
        
        # Critical risk: Direct contact information
        if pii_type_lower in ['phone', 'phone_number', 'email', 'address', 'home_address']:
            return "critical"
        
        # High risk: Identity information
        if pii_type_lower in ['ssn', 'national_id', 'passport', 'credit_card', 'bank_account']:
            return "high"
        
        # Medium risk: Personal details
        if pii_type_lower in ['full_name', 'date_of_birth', 'age', 'workplace', 'job_title', 'school', 'university']:
            return "medium"
        
        # Low risk: General mentions
        return "low"
    
    def _calculate_risk_summary(self, pii_items: List[Dict]) -> Dict[str, int]:
        """
        Count PII items by risk level.
        
        Args:
            pii_items: List of PII items with risk_level field
        
        Returns:
            Dictionary with counts for each risk level
        """
        summary = {
            "critical": 0,
            "high": 0,
            "medium": 0,
            "low": 0
        }
        
        for pii in pii_items:
            risk_level = pii.get("risk_level", "low")
            if risk_level in summary:
                summary[risk_level] += 1
            else:
                # Log warning for unexpected risk level but don't fail
                logger.warning(f"Unexpected risk level '{risk_level}' in PII item, defaulting to 'low'")
                summary["low"] += 1
        
        return summary
    
    def _determine_overall_risk(self, risk_summary: Dict[str, int], impersonations: List[Dict]) -> str:
        """
        Determine overall risk level based on PII exposure and impersonations.
        
        Logic:
        - CRITICAL: Any critical PII OR high-confidence impersonations (≥90%)
        - HIGH: High-risk PII OR medium-confidence impersonations (≥75%)
        - MEDIUM: Medium-risk PII OR low-confidence impersonations (≥70%)
        - LOW: Only low-risk PII, no impersonations
        
        Args:
            risk_summary: Count of PII items by risk level
            impersonations: List of potential impersonations with similarity scores
        
        Returns:
            Overall risk level: "critical", "high", "medium", or "low"
        """
        
        # Check for critical PII
        if risk_summary.get("critical", 0) > 0:
            return "critical"
        
        # Check for high-confidence impersonations
        high_confidence_imp = [imp for imp in impersonations if imp.get("similarity_score", 0) >= 90]
        if high_confidence_imp:
            return "critical"
        
        # Check for high-risk PII
        if risk_summary.get("high", 0) > 0:
            return "high"
        
        # Check for medium-confidence impersonations
        medium_confidence_imp = [imp for imp in impersonations if imp.get("similarity_score", 0) >= 75]
        if medium_confidence_imp:
            return "high"
        
        # Check for medium-risk PII
        if risk_summary.get("medium", 0) > 0:
            return "medium"
        
        # Check for any impersonations
        if impersonations:
            return "medium"
        
        # Only low-risk or no PII
        return "low"

    # =============================================================================
    # NEW TWO-PHASE WORKFLOW METHODS
    # =============================================================================

    async def search_platforms(
        self,
        identifier: str,
        identifier_type: Optional[str] = None,
        platforms: Optional[List[str]] = None,
        max_results_per_platform: int = 5
    ) -> Dict[str, Any]:
        """
        Search platforms for profiles matching identifier (Phase 1 of two-phase workflow).
        
        Args:
            identifier: Search term
            identifier_type: Type of identifier (auto-detected if None)
            platforms: List of platforms to search (defaults to all)
            max_results_per_platform: Max profiles to return per platform
        
        Returns:
            Dictionary with search results grouped by platform
        """
        try:
            # Step 1: Auto-detect identifier type if not provided
            if not identifier_type:
                identifier_type = self.identifier_detector.detect(identifier)
            
            # Step 2: Handle Sinhala transliteration
            original_identifier = identifier
            if identifier_type == "sinhala_name":
                logger.info(f"🇱🇰 Sinhala name detected: '{identifier}' - performing transliteration...")
                transliteration_results = transliterate(identifier)
                if transliteration_results:
                    identifier = transliteration_results[0]  # Use primary transliteration
                    identifier_type = "name"
                    logger.info(f"🇱🇰 Transliterated '{original_identifier}' → '{identifier}'")
            
            # Step 3: Determine platforms to search
            if platforms is None:
                platforms = list(self.COLLECTORS.keys())
            
            # Step 4: Initialize results structure
            platform_results = {}
            platforms_searched = []
            platforms_failed = {}
            
            # Step 5: Search each platform
            for platform in platforms:
                try:
                    logger.info(f"🔍 Searching {platform} for '{identifier}'...")
                    
                    # Get collector for this platform
                    collector_class = self.COLLECTORS.get(platform)
                    if not collector_class:
                        logger.warning(f"No collector available for platform: {platform}")
                        platforms_failed[platform] = f"No collector available for {platform}"
                        continue
                    
                    # Initialize collector with session manager
                    collector = collector_class(self.session_manager)
                    
                    # Perform search-only operation
                    search_results = await collector.search_profiles(
                        identifier=identifier,
                        identifier_type=identifier_type,
                        max_results=max_results_per_platform
                    )
                    
                    # Convert to PlatformProfile format
                    platform_profiles = []
                    for result in search_results:
                        profile = {
                            "profile_id": f"{platform}_{result.get('username', result.get('id', 'unknown'))}",
                            "platform": platform,
                            "display_name": result.get("name", result.get("display_name", "Unknown")),
                            "username": result.get("username"),
                            "profile_url": result.get("url", result.get("profile_url")),
                            "profile_picture_url": result.get("profile_picture", result.get("avatar_url")),
                            "bio": result.get("bio", result.get("description"))[:200] if result.get("bio") or result.get("description") else None,
                            "follower_count": result.get("followers", result.get("follower_count")),
                            "verified": result.get("verified", False),
                            "location": result.get("location"),
                            "additional_info": {
                                key: value for key, value in result.items() 
                                if key not in ["name", "username", "url", "profile_picture", "bio", "followers", "verified", "location"]
                            }
                        }
                        platform_profiles.append(profile)
                    
                    platform_results[platform] = platform_profiles
                    platforms_searched.append(platform)
                    
                    logger.info(f"✅ {platform}: Found {len(platform_profiles)} profiles")
                    
                except Exception as e:
                    logger.error(f"❌ {platform} search failed: {str(e)}")
                    platforms_failed[platform] = str(e)
                    continue
            
            return {
                "identifier_type": identifier_type,
                "platform_results": platform_results,
                "platforms_searched": platforms_searched,
                "platforms_failed": platforms_failed
            }
            
        except Exception as e:
            logger.error(f"Error in search_platforms: {str(e)}")
            raise

    def _store_search_results(self, search_id: str, search_results: Dict[str, Any], identifier: str):
        """Store search results temporarily for analysis phase."""
        # Simple in-memory storage (in production, use Redis or database)
        if not hasattr(self, '_search_cache'):
            self._search_cache = {}
        
        self._search_cache[search_id] = {
            **search_results,
            "identifier": identifier,
            "timestamp": datetime.now()
        }
        
        # Clean up old entries (keep only last 100)
        if len(self._search_cache) > 100:
            oldest_keys = sorted(self._search_cache.keys())[:50]
            for key in oldest_keys:
                del self._search_cache[key]

    async def analyze_selected_profiles(
        self,
        search_id: str,
        selected_profile_ids: List[str],
        analysis_options: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Analyze selected profiles (Phase 2 of two-phase workflow).
        
        Args:
            search_id: ID from platform search
            selected_profile_ids: Profile IDs to analyze
            analysis_options: Analysis configuration
        
        Returns:
            Comprehensive analysis results
        """
        try:
            # Step 1: Retrieve search results
            if not hasattr(self, '_search_cache') or search_id not in self._search_cache:
                raise ValueError(f"Search results not found for ID: {search_id}")
            
            search_data = self._search_cache[search_id]
            identifier = search_data["identifier"]
            
            logger.info(f"🔬 Analyzing {len(selected_profile_ids)} selected profiles for '{identifier}'")
            
            # Step 2: Find selected profiles in search results
            selected_profiles = []
            for platform, profiles in search_data.get("platform_results", {}).items():
                for profile in profiles:
                    if profile["profile_id"] in selected_profile_ids:
                        selected_profiles.append(profile)
            
            if not selected_profiles:
                raise ValueError("No matching profiles found for the selected IDs")
            
            # Step 3: Perform deep analysis on selected profiles
            analyzed_profiles = []
            all_pii = []
            all_posts = []
            
            for profile in selected_profiles:
                platform = profile["platform"]
                
                try:
                    # Get collector for this platform
                    collector_class = self.COLLECTORS.get(platform)
                    if not collector_class:
                        logger.warning(f"No collector available for platform: {platform}")
                        continue
                    
                    collector = collector_class(self.session_manager)
                    
                    # Collect detailed profile data
                    detailed_profile = await collector.collect_profile(
                        profile_url=profile["profile_url"],
                        scrape_posts=analysis_options.get("scrape_posts", False),
                        max_posts=analysis_options.get("max_posts", 10)
                    )
                    
                    # Parse the profile HTML
                    parser = self.PARSERS[platform]()
                    html = detailed_profile.get("html", "")
                    parsed_data = parser.parse(html) if html else {}
                    # Enrich with known metadata from the search-phase profile
                    parsed_data["platform"] = platform
                    parsed_data["profile_url"] = profile.get("profile_url", "")
                    parsed_data["profile_picture_url"] = profile.get("profile_picture_url")
                    # Keep bio/location/workplace from parser; fall back to search data
                    if not parsed_data.get("bio"):
                        parsed_data["bio"] = profile.get("bio")
                    if not parsed_data.get("location"):
                        parsed_data["location"] = profile.get("location")
                    if not parsed_data.get("username"):
                        parsed_data["username"] = profile.get("username")
                    # Also carry over additional fields from search-phase profile
                    if not parsed_data.get("workplace"):
                        parsed_data["workplace"] = profile.get("workplace")
                    if not parsed_data.get("name"):
                        parsed_data["name"] = profile.get("display_name") or profile.get("name")
                    
                    # Also try to extract bio from text_blocks if still None
                    if not parsed_data.get("bio") and detailed_profile.get("text_blocks"):
                        text_blocks = detailed_profile["text_blocks"]
                        # text_blocks is a dict of selector -> text, combine meaningful ones
                        for selector, text in text_blocks.items():
                            if isinstance(text, str) and 15 < len(text) < 1000:
                                parsed_data["bio"] = text
                                break
                    
                    # Combine ALL text_blocks into a single string for deeper
                    # PII extraction (headings, paragraphs, spans, bio divs).
                    # This catches information the parser's DOM extraction missed.
                    all_text_parts = []
                    text_blocks = detailed_profile.get("text_blocks", {})
                    if isinstance(text_blocks, dict):
                        for key, value in text_blocks.items():
                            if isinstance(value, list):
                                for txt in value:
                                    if isinstance(txt, str) and len(txt.strip()) > 5:
                                        all_text_parts.append(txt.strip())
                            elif isinstance(value, str) and len(value.strip()) > 5:
                                all_text_parts.append(value.strip())
                    
                    # Deduplicate and combine, excluding the bio itself (already extracted)
                    bio_text = parsed_data.get("bio", "") or ""
                    unique_texts = []
                    seen_lower = {bio_text.lower()} if bio_text else set()
                    for txt in all_text_parts:
                        if txt.lower() not in seen_lower and len(txt) > 10:
                            seen_lower.add(txt.lower())
                            unique_texts.append(txt)
                    
                    if unique_texts:
                        parsed_data["all_text_content"] = " | ".join(unique_texts[:30])  # cap at 30 blocks
                        logger.info(f"📝 [{platform}] Combined {len(unique_texts)} text blocks for PII extraction")
                    
                    logger.info(f"📊 [{platform}] Parsed profile data: bio={'yes' if parsed_data.get('bio') else 'NO'}, "
                                f"location={parsed_data.get('location')}, workplace={parsed_data.get('workplace')}, "
                                f"education={parsed_data.get('education')}")
                    
                    # Extract PII from profile
                    if analysis_options.get("extract_pii", True):
                        profile_pii = self._extract_profile_pii_sync(parsed_data, platform)
                        all_pii.extend(profile_pii)
                        logger.info(f"📊 [{platform}] Extracted {len(profile_pii)} PII items")
                    
                    # Collect posts if requested
                    if analysis_options.get("scrape_posts", True) and parsed_data.get("posts"):
                        all_posts.extend(parsed_data["posts"])
                    
                    analyzed_profiles.append({
                        **profile,
                        "detailed_data": parsed_data,
                        "analysis_completed": True
                    })
                    
                    logger.info(f"✅ Analyzed {platform} profile: {profile['display_name']}")
                    
                except Exception as e:
                    logger.error(f"❌ Failed to analyze {platform} profile: {str(e)}")
                    analyzed_profiles.append({
                        **profile,
                        "analysis_error": str(e),
                        "analysis_completed": False
                    })
                    continue
            
            # Step 4: Extract PII from posts if available
            if all_posts and analysis_options.get("extract_pii", True):
                posts_pii = await self._extract_posts_pii(all_posts)
                all_pii.extend(posts_pii)
            
            # Step 5: Detect impersonations
            impersonations = []
            if analysis_options.get("detect_impersonations", True):
                impersonations = await self._detect_impersonations_from_profiles(
                    analyzed_profiles, identifier
                )
            
            # Step 6: Calculate risk assessment
            risk_summary = self._summarize_risk_levels(all_pii)
            overall_risk = self._determine_overall_risk(risk_summary, impersonations)
            
            risk_assessment = {
                "overall_risk_level": overall_risk,
                "risk_score": self._calculate_risk_score(risk_summary, impersonations),
                "pii_summary": risk_summary,
                "impersonation_count": len(impersonations),
                "platforms_analyzed": list(set(p["platform"] for p in analyzed_profiles))
            }
            
            # Step 7: Generate recommendations
            recommendations = self._generate_analysis_recommendations(
                risk_assessment, all_pii, impersonations, analyzed_profiles
            )
            
            return {
                "analyzed_profiles": analyzed_profiles,
                "exposed_pii": all_pii,
                "impersonations": impersonations,
                "risk_assessment": risk_assessment,
                "recommendations": recommendations
            }
            
        except Exception as e:
            logger.error(f"Error in analyze_selected_profiles: {str(e)}")
            raise

    def _extract_profile_pii_sync(self, profile_data: Dict[str, Any], platform: str) -> List[Dict[str, Any]]:
        """Extract PII from a single profile using the deep extractor with NER."""
        try:
            # Ensure platform/url are set in the dict for the extractor
            enriched = {**profile_data, "platform": platform}
            if not enriched.get("profile_url"):
                enriched["profile_url"] = profile_data.get("url", "")
            
            # Use deep extraction (NER + regex) instead of basic extraction
            if hasattr(self.pii_extractor, 'extract_from_profile_deep'):
                pii_results = self.pii_extractor.extract_from_profile_deep(enriched)
            else:
                pii_results = self.pii_extractor.extract_from_profile(enriched)
            
            # Also extract PII from additional profile fields that the basic
            # extractor might miss (education, hometown, relationship_status, headline)
            extra_fields = {
                "education": ("education", "Profile education field", "low"),
                "hometown": ("hometown", "Profile hometown field", "medium"),
                "relationship_status": ("relationship_status", "Profile relationship status", "medium"),
                "headline": ("job_title", "Profile headline", "low"),
                "external_url": ("external_url", "Link in bio", "low"),
            }
            
            source_url = enriched.get("profile_url", "")
            existing_values = {(p.get("type"), p.get("value", "").lower()) for p in pii_results}
            
            from app.osint.parsers.profile_parser import is_boilerplate_url
            for field_key, (pii_type, context, risk) in extra_fields.items():
                value = enriched.get(field_key)
                if value and (pii_type, str(value).lower()) not in existing_values:
                    # Skip boilerplate URLs
                    if pii_type == "url" and is_boilerplate_url(str(value)):
                        continue
                    pii_results.append({
                        "type": pii_type,
                        "value": str(value),
                        "platform": platform,
                        "source": f"profile_{field_key}",
                        "source_url": source_url,
                        "context": context,
                        "risk_level": risk
                    })
                    existing_values.add((pii_type, str(value).lower()))
            
            for pii in pii_results:
                pii["source_type"] = "profile"
                pii["platform_name"] = platform.capitalize()
            return pii_results
        except Exception as e:
            logger.error(f"Error extracting PII from profile: {str(e)}")
            return []

    async def _extract_profile_pii(self, profile_data: Dict[str, Any], platform: str) -> List[Dict[str, Any]]:
        """Async wrapper kept for backward compatibility."""
        return self._extract_profile_pii_sync(profile_data, platform)

    async def _extract_posts_pii(self, posts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Extract PII from post content."""
        try:
            all_pii = []
            
            for post in posts[:50]:  # Limit to first 50 posts
                post_text = post.get("content", post.get("text", ""))
                
                if post_text and len(post_text.strip()) > 10:
                    pii_results = await self.pii_extractor.extract_comprehensive_pii(post_text)
                    
                    # Add post metadata to each PII item
                    for pii in pii_results:
                        pii["platform"] = post.get("platform", "unknown")
                        pii["source_url"] = post.get("url", post.get("link", ""))
                        pii["source_type"] = "post"
                        pii["post_date"] = post.get("date", post.get("timestamp"))
                    
                    all_pii.extend(pii_results)
            
            return all_pii
            
        except Exception as e:
            logger.error(f"Error extracting PII from posts: {str(e)}")
            return []

    async def _detect_impersonations_from_profiles(
        self, profiles: List[Dict[str, Any]], original_identifier: str
    ) -> List[Dict[str, Any]]:
        """Detect potential impersonations from analyzed profiles."""
        try:
            impersonations = []
            
            # Group profiles by similar usernames/display names
            name_groups = {}
            for profile in profiles:
                display_name = profile.get("display_name", "").lower()
                username = profile.get("username", "").lower()
                
                # Use display_name as primary key
                if display_name not in name_groups:
                    name_groups[display_name] = []
                name_groups[display_name].append(profile)
            
            # Check for impersonations using the existing detector
            for name, profile_group in name_groups.items():
                if len(profile_group) > 1:
                    # Multiple profiles with same/similar name - potential impersonation
                    for profile in profile_group[1:]:  # Skip first (assume it's real)
                        similarity_score = await self.impersonation_detector.calculate_similarity(
                            profile_group[0], profile  # Compare with first profile
                        )
                        
                        if similarity_score >= 70:  # 70% threshold for impersonation
                            impersonations.append({
                                "target_profile": profile_group[0],
                                "impersonator_profile": profile,
                                "similarity_score": similarity_score,
                                "risk_level": "high" if similarity_score >= 85 else "medium",
                                "detection_method": "profile_comparison",
                                "indicators": [
                                    "Similar display name",
                                    "Multiple profiles with same identity"
                                ]
                            })
            
            return impersonations
            
        except Exception as e:
            logger.error(f"Error detecting impersonations: {str(e)}")
            return []

    def _calculate_risk_score(self, risk_summary: Dict[str, int], impersonations: List[Dict]) -> int:
        """Calculate numerical risk score (0-100)."""
        score = 0
        
        # PII risk scoring
        score += risk_summary.get("critical", 0) * 25
        score += risk_summary.get("high", 0) * 15
        score += risk_summary.get("medium", 0) * 8
        score += risk_summary.get("low", 0) * 3
        
        # Impersonation risk scoring
        for imp in impersonations:
            similarity = imp.get("similarity_score", 0)
            if similarity >= 85:
                score += 20
            elif similarity >= 75:
                score += 15
            else:
                score += 10
        
        return min(score, 100)

    def _generate_analysis_recommendations(
        self,
        risk_assessment: Dict[str, Any],
        pii_items: List[Dict[str, Any]],
        impersonations: List[Dict[str, Any]],
        profiles: List[Dict[str, Any]]
    ) -> List[str]:
        """Generate actionable recommendations based on analysis results."""
        recommendations = []
        
        overall_risk = risk_assessment.get("overall_risk_level", "low")
        
        # Risk-based recommendations
        if overall_risk in ["critical", "high"]:
            recommendations.append("🚨 Immediate Action Required: High-risk PII exposure or impersonation detected")
        
        # PII-specific recommendations
        pii_count = len(pii_items)
        if pii_count > 0:
            recommendations.append(f"📊 Found {pii_count} pieces of exposed PII - review privacy settings")
            
            # Check for specific PII types
            pii_types = set(pii.get("type", "") for pii in pii_items)
            if "phone" in pii_types:
                recommendations.append("📞 Phone number exposed - consider removing from public profiles")
            if "email" in pii_types:
                recommendations.append("📧 Email address exposed - review contact information visibility")
            if "address" in pii_types:
                recommendations.append("🏠 Address information exposed - remove location details")
        
        # Impersonation-specific recommendations
        if impersonations:
            recommendations.append(f"⚠️ {len(impersonations)} potential impersonation(s) detected")
            recommendations.append("🔒 Consider enabling two-factor authentication on all accounts")
            recommendations.append("📋 Report suspicious profiles to platform administrators")
        
        # Platform-specific recommendations
        platforms = risk_assessment.get("platforms_analyzed", [])
        if len(platforms) > 2:
            recommendations.append("🌐 Multiple platform presence detected - ensure consistent privacy settings")
        
        # General recommendations
        if not recommendations:
            recommendations.append("✅ No critical issues found - maintain good privacy practices")
        else:
            recommendations.append("🔍 Regularly monitor your digital footprint for changes")
            recommendations.append("🛡️ Review and update privacy settings on all social platforms")
        
        return recommendations
    # =========================================================================
    # TWO-PHASE WORKFLOW METHODS (USER-CONTROLLED OSINT)
    # =========================================================================

    async def search_platforms(
        self,
        identifier: str,
        identifier_type: Optional[str] = None,
        platforms: Optional[List[str]] = None,
        max_results_per_platform: int = 5
    ) -> Dict[str, Any]:
        """
        Phase 1: Search platforms for profiles matching the identifier.
        
        This method implements the first phase of the two-phase workflow:
        1. Detect if identifier contains Sinhala characters
        2. If Sinhala detected, transliterate to English
        3. Use transliterated identifier for all platform searches
        4. Search each platform using native search (authenticated session)
        5. Return profile search results (NO PII analysis at this stage)
        
        Args:
            identifier: Name or username to search for
            identifier_type: Type of identifier (optional, will auto-detect)
            platforms: List of platforms to search (default: all)
            max_results_per_platform: Maximum profiles per platform (default: 5)
            
        Returns:
            Dict containing:
                - original_identifier: Original input
                - transliterated_identifier: English transliteration (if applicable)
                - identifier_type: Detected identifier type
                - platform_results: Dict mapping platform to list of profiles
                - platforms_searched: List of platforms searched
                - platforms_failed: Dict of platforms that failed with error messages
        """
        
        def normalize_profile(profile: dict, platform: str) -> dict:
            """Normalize profile dict to match PlatformProfile schema"""
            # Generate profile_id from username or URL
            username = profile.get("username") or profile.get("name", "unknown")
            profile_id = f"{platform}_{username}"
            
            # Get display_name (try multiple keys)
            display_name = (
                profile.get("display_name") or 
                profile.get("name") or 
                profile.get("username") or 
                "Unknown User"
            )
            
            pic_url = profile.get("profile_image") or profile.get("profile_picture_url")
            logger.info(f"[normalize_profile] {platform}/{username} profile_image={str(profile.get('profile_image',''))[:60]} → pic_url={'SET' if pic_url else 'NONE'}")
            
            # Create normalized profile matching PlatformProfile schema
            return {
                "profile_id": profile_id,
                "platform": platform,
                "display_name": display_name,
                "username": profile.get("username") or profile.get("name"),
                "profile_url": profile.get("profile_url", ""),
                "profile_picture_url": pic_url,
                "bio": profile.get("bio"),
                "follower_count": profile.get("follower_count"),
                "verified": profile.get("verified", False),
                "location": profile.get("location"),
                "additional_info": {
                    k: v for k, v in profile.items() 
                    if k not in ["name", "username", "profile_url", "profile_image", 
                                 "bio", "follower_count", "verified", "location", 
                                 "profile_picture_url", "display_name", "platform", "workplace"]
                }
            }
        
        try:
            logger.info(f"🔍 Phase 1: Platform search started for '{identifier}'")
            
            # Step 1: Detect identifier type if not provided
            if not identifier_type:
                identifier_type = self.identifier_detector.detect(identifier)
                logger.info(f"Detected identifier type: {identifier_type}")
            
            # Step 2: Handle Sinhala transliteration (Pre-processing)
            original_identifier = identifier
            transliterated_identifier = None
            transliteration_variants = []
            search_identifier = identifier
            
            if identifier_type == "sinhala_name" or self._contains_sinhala(identifier):
                logger.info(f"🇱🇰 Sinhala text detected: '{identifier}' - performing transliteration...")
                
                try:
                    from app.services.transliteration.sinhala_engine import SinhalaTransliterator
                    transliterator = SinhalaTransliterator()
                    transliterations = transliterator.transliterate(identifier)
                    
                    if transliterations:
                        transliterated_identifier = transliterations[0]  # Use primary
                        transliteration_variants = transliterations
                        search_identifier = transliterated_identifier
                        logger.info(f"🇱🇰 Transliterated '{original_identifier}' → '{transliterated_identifier}' ({len(transliteration_variants)} variants)")
                    else:
                        logger.warning(f"Transliteration returned no results for '{identifier}'")
                except Exception as e:
                    logger.error(f"Transliteration failed: {e}")
            
            # Step 3: Determine platforms to search
            if platforms is None:
                platforms = ["instagram", "facebook", "linkedin"]  # Default platforms
            
            # Step 4: Perform native platform search (parallel)
            platform_results = {}
            platforms_searched = []
            platforms_failed = {}
            
            async def search_single_platform(platform: str):
                """Search a single platform and return results."""
                try:
                    logger.info(f"[{platform}] Searching for: {search_identifier}")
                    
                    # Get collector class
                    collector_class = self.COLLECTORS.get(platform)
                    if not collector_class:
                        logger.warning(f"No collector available for {platform}")
                        return platform, {"error": "No collector available"}, False
                    
                    # Initialize collector
                    collector = collector_class(self.session_manager)
                    await collector.initialize_browser()
                    
                    # Perform search (NO post scraping or PII analysis)
                    search_result = await collector.search(
                        identifier=search_identifier,
                        max_results=max_results_per_platform,
                        scrape_posts=False,  # Phase 1: No post scraping
                        max_posts=0
                    )
                    
                    await collector.close_browser()
                    
                    if search_result.get("success"):
                        profiles = search_result.get("profiles", [])
                        logger.info(f"✅ [{platform}] Found {len(profiles)} profiles")
                        return platform, profiles, True
                    else:
                        error_msg = search_result.get("error", "Search failed")
                        logger.warning(f"⚠️  [{platform}] {error_msg}")
                        return platform, {"error": error_msg}, False
                        
                except Exception as e:
                    logger.error(f"❌ [{platform}] Search error: {e}")
                    return platform, {"error": str(e)}, False
            
            # Execute searches in parallel
            search_tasks = [search_single_platform(p) for p in platforms]
            results = await asyncio.gather(*search_tasks, return_exceptions=True)
            
            # Process results
            for result in results:
                if isinstance(result, Exception):
                    logger.error(f"Platform search exception: {result}")
                    continue
                    
                platform, data, success = result
                
                if success:
                    # Normalize profiles to match PlatformProfile schema
                    normalized_profiles = [normalize_profile(p, platform) for p in data]
                    
                    # Convert profile picture URLs to base64 data URLs server-side.
                    # This avoids CDN hotlink-blocking and signed-URL expiry when the
                    # browser tries to load images directly from a different origin.
                    async def embed_pic(profile: dict) -> dict:
                        url = profile.get("profile_picture_url")
                        if not url or url.startswith("data:"):
                            return profile
                        try:
                            import httpx, base64
                            headers = {
                                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                                "Referer": f"https://www.{platform}.com/",
                            }
                            async with httpx.AsyncClient(timeout=8, follow_redirects=True) as client:
                                r = await client.get(url, headers=headers)
                            if r.status_code == 200:
                                ct = r.headers.get("content-type", "image/jpeg").split(";")[0]
                                b64 = base64.b64encode(r.content).decode()
                                profile["profile_picture_url"] = f"data:{ct};base64,{b64}"
                                logger.info(f"[{platform}] Embedded pic for {profile.get('username')} ({len(r.content)} bytes)")
                            else:
                                logger.warning(f"[{platform}] Pic fetch HTTP {r.status_code} for {profile.get('username')}")
                        except Exception as e:
                            logger.warning(f"[{platform}] Pic embed failed for {profile.get('username')}: {e}")
                        return profile
                    
                    normalized_profiles = await asyncio.gather(*[embed_pic(p) for p in normalized_profiles])
                    normalized_profiles = list(normalized_profiles)
                    platform_results[platform] = normalized_profiles
                    platforms_searched.append(platform)
                else:
                    platforms_failed[platform] = data.get("error", "Unknown error")
            
            logger.info(f"✅ Phase 1 complete: {len(platforms_searched)} platforms searched successfully")
            
            return {
                "original_identifier": original_identifier,
                "transliterated_identifier": transliterated_identifier,
                "transliteration_variants": transliteration_variants,
                "identifier_type": identifier_type,
                "platform_results": platform_results,
                "platforms_searched": platforms_searched,
                "platforms_failed": platforms_failed
            }
            
        except Exception as e:
            logger.error(f"Error in search_platforms: {e}")
            raise

    async def analyze_selected_profiles(
        self,
        search_id: str,
        selected_profile_ids: List[str],
        analysis_options: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Phase 3: Perform targeted analysis on user-selected profiles.
        
        This method implements the third phase of the two-phase workflow:
        1. Retrieve selected profiles from cached search results
        2. Navigate to each selected profile
        3. Extract publicly visible content (bio, posts if requested)
        4. Perform PII analysis to identify exposed data
        5. Perform impersonation detection
        6. Return structured results with PII and impersonations
        
        Args:
            search_id: Unique search ID from Phase 1
            selected_profile_ids: List of profile IDs user selected
            analysis_options: Dict with options:
                - scrape_posts: bool (default: True)
                - max_posts: int (default: 20)
                - detect_impersonations: bool (default: True)
                - extract_pii: bool (default: True)
                - generate_report: bool (default: True)
                
        Returns:
            Dict containing:
                - exposed_pii: List of PII items found
                - possible_impersonations: List of impersonation flags
                - analyzed_profiles: List of profiles with analysis data
                - risk_assessment: Overall risk scoring
                - recommendations: Actionable recommendations
        """
        try:
            logger.info(f"🔬 Phase 3: Analyzing {len(selected_profile_ids)} selected profiles")
            logger.info(f"Search ID: {search_id}")
            
            # Set default analysis options
            if analysis_options is None:
                analysis_options = {}
            
            scrape_posts = analysis_options.get("scrape_posts", False)
            max_posts = analysis_options.get("max_posts", 10)
            detect_impersonations = analysis_options.get("detect_impersonations", True)
            extract_pii = analysis_options.get("extract_pii", True)
            
            # Step 1: Retrieve search results from cache
            search_results = self._get_cached_search_results(search_id)
            if not search_results:
                raise ValueError(f"Search results not found for search_id: {search_id}")
            
            original_identifier = search_results.get("original_identifier", "")
            platform_results = search_results.get("platform_results", {})
            
            # Step 2: Find selected profiles
            selected_profiles = []
            logger.info(f"DEBUG: Selected profile IDs from request: {selected_profile_ids}")
            for platform, profiles in platform_results.items():
                logger.info(f"DEBUG: Platform '{platform}' has {len(profiles)} profiles")
                for profile in profiles:
                    # Use the same profile_id format as Phase 1 normalization (underscore, not colon)
                    profile_id = profile.get("profile_id")
                    if not profile_id:
                        # Fallback: generate profile_id if missing
                        username = profile.get("username") or profile.get("name", "unknown")
                        profile_id = f"{platform}_{username}"
                    
                    logger.info(f"DEBUG: Checking profile_id '{profile_id}' against selected IDs")
                    
                    if profile_id in selected_profile_ids:
                        profile["platform"] = platform
                        selected_profiles.append(profile)
                        logger.info(f"DEBUG: ✅ MATCHED profile_id '{profile_id}'")
            
            logger.info(f"Found {len(selected_profiles)} profiles to analyze")
            
            # Step 3: Collect detailed data from each profile
            analyzed_profiles = []
            all_pii = []
            
            for profile in selected_profiles:
                try:
                    platform = profile.get("platform")
                    profile_url = profile.get("profile_url")
                    
                    logger.info(f"Analyzing {platform} profile: {profile_url}")
                    
                    # Get collector
                    collector_class = self.COLLECTORS.get(platform)
                    if not collector_class:
                        continue
                    
                    collector = collector_class(self.session_manager)
                    await collector.initialize_browser()
                    
                    # Collect profile data with optional post scraping
                    collect_result = await collector.collect(
                        url=profile_url,
                        scrape_posts=scrape_posts,
                        max_posts=max_posts
                    )
                    
                    await collector.close_browser()
                    
                    if collect_result.get("success"):
                        # Extract text content
                        text_blocks = collect_result.get("text_blocks", {})
                        posts = collect_result.get("posts", [])
                        
                        logger.info(f"[Phase3] {platform} collect OK: {len(text_blocks)} text block groups, {len(posts)} posts")
                        
                        # Combine text for PII extraction
                        all_text = []
                        for text_list in text_blocks.values():
                            if isinstance(text_list, list):
                                all_text.extend(text_list)
                            elif isinstance(text_list, str):
                                all_text.append(text_list)
                        
                        profile_text = " ".join(all_text)
                        logger.info(f"[Phase3] {platform} profile_text length: {len(profile_text)} chars")
                        
                        # Add posts text
                        for post in posts[:max_posts]:
                            post_text = post.get("content", post.get("text", ""))
                            if post_text:
                                all_text.append(post_text)
                        
                        # Step 4: Extract PII (if enabled)
                        # Use extract_from_profile_deep which runs NER (person names,
                        # orgs, locations), exposes bio_content as a labeled PII item,
                        # full_name, email, phone, URL, @mentions, hashtags,
                        # age/birthday, and processes extra profile text with NER.
                        profile_pii = []
                        if extract_pii:
                            # First, parse the raw HTML with the platform-specific
                            # parser to extract structured fields: bio, location,
                            # workplace, education, hometown, relationship_status,
                            # headline, external_url.  This gives much richer data
                            # than relying on generic text_blocks alone.
                            parsed_structured = {}
                            html_content = collect_result.get("html", "")
                            if html_content:
                                parser_class = self.PARSERS.get(platform)
                                if parser_class:
                                    try:
                                        parser_instance = parser_class()
                                        # Pass profile_text as extra_text for Facebook
                                        # so the parser can search text_blocks when
                                        # the HTML DOM text is obfuscated by React.
                                        if platform == "facebook":
                                            parsed_structured = parser_instance.parse(
                                                html_content, extra_text=profile_text
                                            )
                                        else:
                                            parsed_structured = parser_instance.parse(html_content)
                                        logger.info(
                                            f"[Phase3] {platform} HTML parsed: "
                                            f"bio_len={len(parsed_structured.get('bio') or '')}, "
                                            f"location={parsed_structured.get('location')}, "
                                            f"workplace={parsed_structured.get('workplace')}, "
                                            f"education={parsed_structured.get('education')}"
                                        )
                                    except Exception as parse_err:
                                        logger.warning(f"[Phase3] HTML parse failed for {platform}: {parse_err}")

                            # Merge: parser HTML wins for bio/name/username;
                            # search-result profile fills any gaps.
                            merged_bio = (
                                parsed_structured.get("bio")
                                or profile.get("bio")
                                or profile_text[:2000]
                                or ""
                            )

                            # ── Fallback: extract structured fields from
                            # profile_text (text_blocks) when the HTML parser
                            # didn't find them.  Facebook's React DOM often
                            # obfuscates text for BeautifulSoup, but the
                            # text_blocks extractor captures clean visible text.
                            #
                            # NOTE: The About-page collector (below) produces
                            # cleaner data, so these regex-based fallbacks are
                            # intentionally only used when the About page also
                            # has nothing.  We store them in a separate dict
                            # and merge later, AFTER the About page is merged.
                            _fb_text_fallback = {}
                            if profile_text and platform == "facebook":
                                import re as _re
                                _combined_loc_home = _re.search(
                                    r'(?:Lives? in|Current city|Located in)\s+(.+?)\s+(?:From|Hometown)\s+(.+?)(?=\s*(?:More\b|All\b|About\b|Friends\b|Photos\b|Videos\b|Posts\b|Reels\b|Facebook\b|$))',
                                    profile_text,
                                    _re.IGNORECASE,
                                )
                                if _combined_loc_home:
                                    _fb_text_fallback["location"] = _combined_loc_home.group(1).strip()[:200]
                                    _fb_text_fallback["hometown"] = _combined_loc_home.group(2).strip()[:200]
                                # Boundary: stop capture at Facebook UI chrome
                                _B = (
                                    r'(?=\s*(?:'
                                    r'More\b|All\b|About\b|Friends\b|Photos\b|'
                                    r'Videos\b|Check-ins\b|Posts\b|Reels\b|'
                                    r'Events\b|Likes\b|Followers\b|Following\b|'
                                    r'Personal details\b|Details about\b|'
                                    r'See more\b|See less\b|Edit\b|Add\b|'
                                    r'Intro\b|Featured\b|Overview\b|'
                                    r'Education\b|Work\b|Places lived\b|'
                                    r'Contact and basic info\b|'
                                    r'Family and relationships\b|'
                                    r'Life events\b|Facebook\b|Filters\b|'
                                    r'Male\b|Female\b|$'
                                    r'))'
                                )
                                _fb_field_patterns = {
                                    "workplace": [
                                        rf'(?:Works? at|Working at)\s+(.+?){_B}',
                                    ],
                                    "education": [
                                        rf'(?:Studied|Studies|Went to|Goes to)\s+(?:at\s+)?(.+?){_B}',
                                    ],
                                    "location": [
                                        rf'(?:Lives? in)\s+(.+?){_B}',
                                    ],
                                    "hometown": [
                                        rf'(?:From)\s+(.+?){_B}',
                                    ],
                                }
                                for _fkey, _pats in _fb_field_patterns.items():
                                    if _fkey in _fb_text_fallback:
                                        continue
                                    for _pat in _pats:
                                        _m = _re.search(_pat, profile_text, _re.IGNORECASE)
                                        if _m:
                                            _fb_text_fallback[_fkey] = _m.group(1).strip()[:200]
                                            break

                            # ── Facebook About page: use structured data from the
                            # About page the collector scraped separately.
                            if platform == "facebook":
                                about_data = collect_result.get("about_data", {})
                                if about_data:
                                    # ── Sanitize about_data: remove any residual
                                    # Facebook UI chrome that slipped through the
                                    # JS-level skip list. ──
                                    _fb_junk = {
                                        'add friend', 'find friends', 'message',
                                        'more', 'all', 'follow', 'following',
                                        'cancel request', 'respond', 'unfriend',
                                        'overview', 'intro', 'featured',
                                        'photos', 'videos', 'posts', 'reels',
                                        'events', 'check-ins', 'friends',
                                        'work and education', 'places lived',
                                        'contact and basic info',
                                        'family and relationships',
                                        'details about you', 'life events',
                                        'no recent to show', 'nothing to show',
                                        'no workplaces to show',
                                        'no places to show',
                                        'no schools to show',
                                        'no colleges to show',
                                        'no contact info to show',
                                        'no basic info to show',
                                        'no relationship info to show',
                                        'no family members to show',
                                        'no websites to show',
                                        'no social links to show',
                                        'no details to show',
                                        'no life events to show',
                                        "this page isn't available",
                                        'go to feed', 'go back', 'visit help centre',
                                        'search facebook',
                                        'work', 'education', 'places',
                                        'relationship', 'contact info',
                                        'basic info', 'details', 'life events',
                                        'social media', 'family members',
                                        'category', 'names',
                                    }
                                    import re as _re_junk
                                    def _fb_is_junk(text: str) -> bool:
                                        t = text.strip().lower()
                                        if t in _fb_junk:
                                            return True
                                        if _re_junk.match(r'^\d[\d,.\s]*\s*(friends?|followers?|following|mutual)', t):
                                            return True
                                        if len(t) <= 2:
                                            return True
                                        return False

                                    def _fb_is_person_name(text: str) -> bool:
                                        s = text.strip()
                                        if not s:
                                            return False
                                        if _re_junk.search(r'https?://|www\.|@|\d', s):
                                            return False
                                        return bool(_re_junk.match(r'^[A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,2}$', s))

                                    def _fb_valid_work_entry(text: str) -> bool:
                                        t = text.strip()
                                        low = t.lower()
                                        if not t or _fb_is_junk(t) or _fb_is_person_name(t):
                                            return False
                                        if low in {"more", "all", "overview", "intro", "featured"}:
                                            return False
                                        work_kw = (
                                            "work", "works", "working", "worked", "employee", "employed",
                                            "company", "ltd", "inc", "pvt", "group", "studio", "media",
                                            "hospital", "bank", "restaurant", "manager", "engineer",
                                            "developer", "consultant", "analyst", "founder", "director",
                                            "ceo", "cto", "coo", "cfo", "academy", "school", "college",
                                            "university", "institute", "vidyalaya"
                                        )
                                        if any(k in low for k in work_kw):
                                            return True
                                        if _re_junk.fullmatch(r'[A-Z][A-Z0-9&\-\.]{1,10}', t):
                                            return True
                                        return False

                                    def _fb_valid_education_entry(text: str) -> bool:
                                        t = text.strip()
                                        low = t.lower()
                                        if not t or _fb_is_junk(t) or _fb_is_person_name(t):
                                            return False
                                        if low in {"more", "all", "overview", "intro", "featured", "education"}:
                                            return False
                                        # Items that start with a job title prefix are workplace
                                        # entries misclassified as education (e.g. "Owner and CEO at
                                        # Yahansa Academy" contains "academy" but is a workplace).
                                        import re as _re_edu
                                        if _re_edu.match(
                                            r'^(owner|ceo|cto|coo|cfo|director|manager|founder|co-founder'
                                            r'|consultant|analyst|engineer|developer|works?\s+at'
                                            r'|worked\s+at|working\s+at|employed\s+at|host\s+at)\b',
                                            low
                                        ):
                                            return False
                                        edu_kw = (
                                            "school", "college", "university", "institute", "academy",
                                            "vidyalaya", "studied", "studies", "went to", "class of", "graduated"
                                        )
                                        # No len-fallback: require an explicit education keyword
                                        return any(k in low for k in edu_kw)

                                    def _fb_valid_basic_info_entry(text: str) -> bool:
                                        t = text.strip()
                                        low = t.lower()
                                        if not t or _fb_is_junk(t) or _fb_is_person_name(t):
                                            return False
                                        keep_kw = (
                                            "birth", "born", "birthday", "gender", "male", "female",
                                            "email", "mail", "phone", "mobile", "tel", "website", "http",
                                            "www.", "language", "languages", "lives in", "from ", "hometown",
                                            "current city", "located in", "relationship", "single", "married",
                                            "engaged", "divorced", "widowed", "instagram", "facebook", "twitter",
                                            "tiktok", "youtube", "x.com", "@"
                                        )
                                        return any(k in low for k in keep_kw)

                                    for _key in (
                                        'work', 'education', 'places', 'relationship',
                                        'basic_info', 'contact', 'personal_details', 'life_events'
                                    ):
                                        if _key in about_data and isinstance(about_data[_key], list):
                                            about_data[_key] = [
                                                it for it in about_data[_key]
                                                if not _fb_is_junk(it)
                                            ]

                                    about_data['work'] = [it for it in about_data.get('work', []) if _fb_valid_work_entry(it)]
                                    about_data['education'] = [it for it in about_data.get('education', []) if _fb_valid_education_entry(it)]
                                    about_data['basic_info'] = [it for it in about_data.get('basic_info', []) if _fb_valid_basic_info_entry(it)]
                                    about_data['contact'] = [it for it in about_data.get('contact', []) if _fb_valid_basic_info_entry(it)]
                                    about_data['personal_details'] = [it for it in about_data.get('personal_details', []) if _fb_valid_basic_info_entry(it)]
                                    about_data['life_events'] = [it for it in about_data.get('life_events', []) if _fb_valid_basic_info_entry(it)]

                                    logger.info(f"[Phase3] Facebook About page data available: "
                                                f"work={len(about_data.get('work', []))}, "
                                                f"education={len(about_data.get('education', []))}, "
                                                f"places={len(about_data.get('places', []))}, "
                                                f"relationship={len(about_data.get('relationship', []))}, "
                                                f"basic_info={len(about_data.get('basic_info', []))}, "
                                                f"contact={len(about_data.get('contact', []))}, "
                                                f"personal_details={len(about_data.get('personal_details', []))}, "
                                                f"life_events={len(about_data.get('life_events', []))}")

                                    # Work -> workplace (first validated)
                                    if not parsed_structured.get("workplace") and about_data.get("work"):
                                        parsed_structured["workplace"] = about_data["work"][0].strip()[:200]
                                        logger.info(f"[Phase3] Facebook About: workplace={parsed_structured['workplace']}")

                                    # Education -> education (first validated)
                                    if not parsed_structured.get("education") and about_data.get("education"):
                                        parsed_structured["education"] = about_data["education"][0].strip()[:200]
                                        logger.info(f"[Phase3] Facebook About: education={parsed_structured['education']}")

                                    # Places -> location / hometown
                                    if about_data.get("places"):
                                        import re as _re2
                                        for place_text in about_data["places"]:
                                            pt = place_text.strip()
                                            pt_low = pt.lower()
                                            if not parsed_structured.get("location") and ('lives in' in pt_low or 'current city' in pt_low or 'located in' in pt_low):
                                                _m = _re2.search(r'(?:Lives? in|Current city|Located in)\s+(.+)', pt, _re2.IGNORECASE)
                                                if _m:
                                                    parsed_structured["location"] = _m.group(1).strip()[:200]
                                                    logger.info(f"[Phase3] Facebook About: location={parsed_structured['location']}")
                                            elif not parsed_structured.get("hometown") and ('from ' in pt_low or 'hometown' in pt_low):
                                                _m = _re2.search(r'(?:From|Hometown)\s+(.+)', pt, _re2.IGNORECASE)
                                                if _m:
                                                    parsed_structured["hometown"] = _m.group(1).strip()[:200]
                                                    logger.info(f"[Phase3] Facebook About: hometown={parsed_structured['hometown']}")
                                        # Do not force ambiguous raw place text into location/hometown.

                                    # Relationship
                                    if not parsed_structured.get("relationship_status") and about_data.get("relationship"):
                                        parsed_structured["relationship_status"] = about_data["relationship"][0].strip()[:200]
                                        logger.info(f"[Phase3] Facebook About: relationship_status={parsed_structured['relationship_status']}")

                                    # Basic info / contact / personal details / life events
                                    # are stored for explicit PII emission later.
                                    merged_about_info = []
                                    for info_key in ("basic_info", "contact", "personal_details", "life_events"):
                                        for info_item in about_data.get(info_key, []) or []:
                                            if info_item not in merged_about_info:
                                                merged_about_info.append(info_item)
                                    if merged_about_info:
                                        parsed_structured["_about_basic_info"] = merged_about_info
                                        logger.info(f"[Phase3] Facebook About: {len(merged_about_info)} combined info items")

                                    # Multiple work/education entries
                                    if about_data.get("work") and len(about_data["work"]) > 1:
                                        parsed_structured["_about_work_all"] = about_data["work"]
                                    if about_data.get("education") and len(about_data["education"]) > 1:
                                        parsed_structured["_about_education_all"] = about_data["education"]

                            # ── Text-fallback merge: only fill fields the About
                            # page collector didn't populate.
                            if platform == "facebook" and _fb_text_fallback:
                                for _fk, _fv in _fb_text_fallback.items():
                                    if not parsed_structured.get(_fk) and _fv:
                                        parsed_structured[_fk] = _fv
                                        logger.info(f"[Phase3] {platform} text-fallback: {_fk}={_fv}")

                            # Split parser-combined location+hometown values like
                            # "Colombo, Sri Lanka From Kottawa, Sri Lanka".
                            if platform == "facebook" and parsed_structured.get("location"):
                                import re as _re_fix
                                _loc = str(parsed_structured.get("location", "")).strip()
                                _m_loc_home = _re_fix.search(r'^(.*?)\s+(?:From|Hometown)\s+(.+)$', _loc, _re_fix.IGNORECASE)
                                if _m_loc_home:
                                    parsed_structured["location"] = _m_loc_home.group(1).strip()[:200]
                                    if not parsed_structured.get("hometown"):
                                        parsed_structured["hometown"] = _m_loc_home.group(2).strip()[:200]
                                    logger.info(f"[Phase3] Facebook split location/hometown: location={parsed_structured['location']} | hometown={parsed_structured.get('hometown','')}")

                            # Build comprehensive profile dict for the deep extractor
                            profile_for_pii = {
                                "platform": platform,
                                "profile_url": profile_url,
                                "bio": merged_bio,
                                "username": (
                                    parsed_structured.get("username")
                                    or profile.get("username", "")
                                ),
                                "name": (
                                    parsed_structured.get("name")
                                    or profile.get("display_name")
                                    or profile.get("name", "")
                                ),
                                "display_name": (
                                    parsed_structured.get("name")
                                    or profile.get("display_name")
                                    or profile.get("name", "")
                                ),
                                "location": (
                                    parsed_structured.get("location")
                                    or profile.get("location", "")
                                ),
                                "workplace": (
                                    parsed_structured.get("workplace")
                                    or profile.get("workplace", "")
                                ),
                                "education": (
                                    parsed_structured.get("education")
                                    or profile.get("education", "")
                                ),
                                "hometown": (
                                    parsed_structured.get("hometown")
                                    or profile.get("hometown", "")
                                ),
                                "relationship_status": (
                                    parsed_structured.get("relationship_status")
                                    or profile.get("relationship_status", "")
                                ),
                                # all_text_content gives the deep extractor a second
                                # NER + regex pass over the full collected page text
                                "all_text_content": profile_text,
                            }

                            # Deep extractor: NER entities (PERSON/ORG/GPE),
                            # bio_content PII item, full_name, email, phone, URL,
                            # @mentions, hashtags, age/birthday from bio & extra text.
                            profile_pii = self.pii_extractor.extract_from_profile_deep(profile_for_pii)
                            logger.info(f"[Phase3] {platform} extract_from_profile_deep returned {len(profile_pii)} PII items")

                            for pii_item in profile_pii:
                                if pii_item.get("type") == "full_name":
                                    pii_item["risk_level"] = "low"

                            # Supplement with structured fields that extract_from_profile_deep
                            # doesn't surface as explicitly labeled items.
                            import re as _re3
                            extra_field_map = [
                                ("education",           "education",            "low",    "Profile education / school field"),
                                ("hometown",            "hometown",             "medium", "Profile hometown field"),
                                ("relationship_status", "relationship_status",  "medium", "Profile relationship status field"),
                                ("headline",            "job_title",            "low",    "Profile headline / job title field"),
                                ("job_title",           "job_title",            "low",    "Profile headline / job title field"),
                                ("external_url",        "url",                  "low",    "Profile external link"),
                            ]
                            # Track emitted types to avoid duplicates.
                            # Pre-seed from extract_from_profile_deep results so
                            # the extra_field_map loop doesn't re-emit the same items.
                            emitted_extra = set()
                            for existing in profile_pii:
                                _et = existing.get("type", "")
                                _ev = str(existing.get("value", "")).strip().lower()[:100]
                                if _et and _ev:
                                    emitted_extra.add((_et, _ev))
                            for field_key, pii_type, risk, ctx in extra_field_map:
                                val = (
                                    parsed_structured.get(field_key)
                                    or profile.get(field_key, "")
                                )
                                if val and str(val).strip():
                                    val_str = str(val).strip()
                                    val_low = val_str.lower()

                                    # Drop known Facebook placeholder / UI-noise values.
                                    if val_low in {
                                        "this page isn't available", "go to feed",
                                        "go back", "visit help centre"
                                    }:
                                        continue

                                    # Reuse extractor guardrails for structured fallback fields.
                                    if pii_type in {"location", "hometown", "workplace", "education", "relationship_status"}:
                                        try:
                                            if self.pii_extractor._is_profile_field_noise(val_str, pii_type):
                                                continue
                                        except Exception:
                                            pass

                                    if pii_type == "relationship_status":
                                        if val_low in {
                                            "all likes", "likes", "all", "more", "see more",
                                            "followers", "following", "friends", "photos", "videos", "reels", "posts"
                                        }:
                                            continue
                                        if _re3.search(r'\b(all\s+likes|likes|followers?|following|friends?|photos?|videos?|reels?|posts?)\b', val_low):
                                            continue

                                    # Drop weak workplace fallbacks that are likely nicknames.
                                    if pii_type == "organization" and _re3.match(r'^\([^)]{1,40}\)$', val_str):
                                        continue

                                    if pii_type == "organization":
                                        if val_low in {"more", "see more"}:
                                            continue
                                        org_kw = (
                                            "company", "ltd", "inc", "pvt", "group", "studio", "media",
                                            "school", "college", "university", "hospital", "bank", "restaurant",
                                            "works at", "working at", "employed", "institute", "academy"
                                        )
                                        if len(val_str) > 35 and not any(k in val_low for k in org_kw):
                                            continue

                                    # Drop weak education fallback values that look like usernames.
                                    if pii_type == "education":
                                        if (
                                            _re3.match(r'^[A-Za-z0-9._-]{3,}$', val_str)
                                            and ' ' not in val_str
                                            and (any(ch.isdigit() for ch in val_str) or val_str == val_str.lower())
                                        ):
                                            continue
                                        if val_low in {"university", "school", "college", "more", "see more"}:
                                            continue

                                    dedup_key = (pii_type, str(val).strip().lower())
                                    if dedup_key in emitted_extra:
                                        continue
                                    emitted_extra.add(dedup_key)
                                    profile_pii.append({
                                        "type": pii_type,
                                        "value": val_str,
                                        "platform": platform,
                                        "platform_name": platform.capitalize(),
                                        "source": f"profile_{field_key}",
                                        "source_url": profile_url,
                                        "context": ctx,
                                        "risk_level": risk,
                                    })

                            # Handle "urls" list from parser (Facebook stores URLs as list, not "external_url")
                            parsed_urls = parsed_structured.get("urls", [])
                            if isinstance(parsed_urls, list):
                                from app.osint.parsers.profile_parser import is_boilerplate_url
                                for ext_url in parsed_urls[:5]:
                                    if ext_url and str(ext_url).strip():
                                        url_str = str(ext_url).strip()
                                        # Skip boilerplate platform URLs
                                        if is_boilerplate_url(url_str):
                                            continue
                                        dedup_key = ("url", url_str.lower())
                                        if dedup_key not in emitted_extra:
                                            emitted_extra.add(dedup_key)
                                            profile_pii.append({
                                                "type": "external_url",
                                                "value": url_str,
                                                "platform": platform,
                                                "platform_name": platform.capitalize(),
                                                "source": "profile_urls",
                                                "source_url": profile_url,
                                                "context": "External link on profile",
                                                "risk_level": "low",
                                            })

                            # ── Facebook About page: emit extra PII from basic_info,
                            # additional work entries, additional education entries
                            if platform == "facebook" and parsed_structured:
                                import re as _re3
                                allowed_about_types = {
                                    "birthday", "phone", "email", "gender", "url",
                                    "language", "username", "location", "education",
                                    "workplace", "relationship_status"
                                }

                                # Basic info items (birthday, gender, phone, etc.)
                                for info_text in parsed_structured.get("_about_basic_info", []):
                                    raw_info = info_text.strip()
                                    if not raw_info:
                                        continue
                                    info_low = raw_info.lower()
                                    # Skip Facebook UI label placeholders (empty field prompts shown when no data entered)
                                    _fb_ui_labels = {
                                        "date of birth", "birth date", "birth year",
                                        "current city or town", "current city", "hometown",
                                        "relationship status", "location",
                                        "add a workplace", "add a school", "add your hometown",
                                        "add a city", "add a phone number", "add your email",
                                        "add a website", "add your birthday", "add your gender",
                                    }
                                    if info_low in _fb_ui_labels:
                                        continue
                                    if info_low in {
                                        "gender", "language", "languages", "social media",
                                        "category", "names", "family members", "instagram",
                                        "facebook", "twitter", "x.com", "youtube", "tiktok"
                                    }:
                                        continue
                                    if _re3.search(r'^\d[\d,. ]*\s*(followers?|following|friends?)\b', info_low):
                                        continue
                                    if len(raw_info) > 180 and not _re3.search(r'https?://|www\.|@|\b\d{7,}\b', raw_info):
                                        continue

                                    # Determine PII type from content
                                    if any(kw in info_low for kw in ('birth', 'born', 'birthday')):
                                        pii_type, risk = "birthday", "high"
                                        # Try to extract just the date; skip entry if no parseable date found
                                        # (avoids emitting bare label text like "Date of birth")
                                        date_m = _re3.search(r'(\w+ \d{1,2},?\s*\d{0,4}|\d{1,2}[/.-]\d{1,2}[/.-]\d{2,4})', info_text)
                                        if not date_m:
                                            continue
                                        val = date_m.group(1).strip()
                                    elif any(kw in info_low for kw in ('phone', 'mobile', 'tel')):
                                        pii_type, risk = "phone", "critical"
                                        phone_m = _re3.search(r'[\d+().\s-]{7,}', info_text)
                                        val = phone_m.group(0).strip() if phone_m else raw_info
                                    elif any(kw in info_low for kw in ('email', 'mail')):
                                        pii_type, risk = "email", "critical"
                                        email_m = _re3.search(r'[\w.+-]+@[\w.-]+\.\w+', info_text)
                                        val = email_m.group(0).strip() if email_m else raw_info
                                    elif any(kw in info_low for kw in ('gender', 'male', 'female')):
                                        pii_type, risk = "gender", "medium"
                                        if info_low == "gender":
                                            continue
                                        g_m = _re3.search(r'\b(male|female|non-binary|other)\b', info_low)
                                        val = g_m.group(1).title() if g_m else raw_info
                                    elif any(kw in info_low for kw in ('website', 'http', 'www.')):
                                        pii_type, risk = "url", "low"
                                        url_m = _re3.search(r'https?://\S+|www\.\S+', info_text)
                                        val = url_m.group(0).strip() if url_m else raw_info
                                    elif 'language' in info_low or 'languages' in info_low:
                                        pii_type, risk = "language", "low"
                                        val = raw_info
                                        if info_low in {"language", "languages"}:
                                            continue
                                    elif 'instagram' in info_low or 'facebook' in info_low or 'tiktok' in info_low or 'youtube' in info_low or 'x.com' in info_low or 'twitter' in info_low:
                                        username_m = _re3.search(r'@([A-Za-z0-9._]{3,})', raw_info)
                                        if not username_m and not _re3.search(r'(instagram|facebook|twitter|x\.com|youtube|tiktok)\s*[:|\-]', info_low):
                                            continue
                                        pii_type, risk = "username", "low"
                                        val = raw_info
                                        if username_m:
                                            val = username_m.group(1)
                                        val = _re3.sub(r'[_\-]?(instagram|facebook|twitter|x|youtube|tiktok)$', '', val, flags=_re3.IGNORECASE).strip(' _.-')
                                    elif any(kw in info_low for kw in ('lives in', 'from ', 'hometown', 'current city', 'located in', 'address')):
                                        pii_type, risk = "location", "medium"
                                        val = raw_info
                                    elif any(kw in info_low for kw in ('studied', 'studies', 'went to', 'goes to', 'university', 'college', 'school', 'class of', 'graduated')):
                                        pii_type, risk = "education", "low"
                                        val = raw_info
                                    elif any(kw in info_low for kw in ('works at', 'working at', 'worked at', 'employed', 'job', 'position', 'manager', 'engineer', 'developer', 'consultant', 'analyst', 'founder', 'director', 'ceo', 'cto', 'coo', 'cfo')):
                                        pii_type, risk = "workplace", "low"
                                        val = raw_info
                                    elif any(kw in info_low for kw in ('relationship', 'single', 'married', 'engaged', 'divorced', 'widowed')):
                                        pii_type, risk = "relationship_status", "medium"
                                        val = raw_info
                                    else:
                                        continue

                                    dedup_key = (pii_type, val.lower()[:100])
                                    val_low = val.strip().lower()
                                    if pii_type not in allowed_about_types:
                                        continue
                                    if val_low in {
                                        'gender', 'language', 'languages',
                                        'instagram', 'facebook', 'social media',
                                        'category', 'names', 'family members'
                                    }:
                                        continue
                                    if pii_type == "workplace" and _re3.search(r'^\d[\d,. ]*\s*(followers?|following|friends?)\b', val_low):
                                        continue
                                    if pii_type == "education" and val_low in {"university", "school", "college"}:
                                        continue
                                    if pii_type == "username" and val_low in {"instagram", "facebook", "twitter", "youtube", "tiktok", "x.com"}:
                                        continue
                                    if dedup_key not in emitted_extra and val:
                                        emitted_extra.add(dedup_key)
                                        profile_pii.append({
                                            "type": pii_type,
                                            "value": val[:300],
                                            "platform": platform,
                                            "platform_name": platform.capitalize(),
                                            "source": "about_page",
                                            "source_url": profile_url,
                                            "context": "Facebook About page - Basic Info",
                                            "risk_level": risk,
                                        })

                                # Additional work entries (2nd, 3rd, etc.)
                                for extra_work in parsed_structured.get("_about_work_all", [])[1:4]:
                                    val = extra_work.strip()[:200]
                                    val_low = val.lower()
                                    if not val:
                                        continue
                                    if _re3.search(r'^\d[\d,. ]*\s*(followers?|following|friends?)\b', val_low):
                                        continue
                                    if len(val) > 140 and not any(k in val_low for k in (
                                        'work', 'works', 'worked', 'engineer', 'developer', 'manager',
                                        'consultant', 'analyst', 'founder', 'director', 'ceo', 'cto', 'coo', 'cfo'
                                    )):
                                        continue

                                    # Reclassify obvious education institutions captured in work list,
                                    # but keep entries that start with a job title (e.g. "Owner and CEO at Academy X").
                                    _job_title_start = bool(_re3.match(
                                        r'^(owner|ceo|cto|coo|cfo|director|manager|founder|head of|vp |vice president'
                                        r'|president|chairman|officer|associate|senior|junior|lead)\b',
                                        val_low
                                    ))
                                    if not _job_title_start and any(k in val_low for k in ("vidyalaya", "school", "college", "university", "academy", "institute")):
                                        dedup_key = ("education", val.lower())
                                        if dedup_key not in emitted_extra and val:
                                            emitted_extra.add(dedup_key)
                                            profile_pii.append({
                                                "type": "education",
                                                "value": val,
                                                "platform": platform,
                                                "platform_name": platform.capitalize(),
                                                "source": "about_page",
                                                "source_url": profile_url,
                                                "context": "Facebook About page - Education",
                                                "risk_level": "low",
                                            })
                                        continue

                                    # Drop likely person names (e.g., two/three title-case tokens) from workplace.
                                    if _re3.match(r'^[A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,2}$', val):
                                        continue

                                    dedup_key = ("workplace", val.lower())
                                    if dedup_key not in emitted_extra and val:
                                        emitted_extra.add(dedup_key)
                                        profile_pii.append({
                                            "type": "workplace",
                                            "value": val,
                                            "platform": platform,
                                            "platform_name": platform.capitalize(),
                                            "source": "about_page",
                                            "source_url": profile_url,
                                            "context": "Facebook About page - Work",
                                            "risk_level": "low",
                                        })

                                # Additional education entries (2nd, 3rd, etc.)
                                for extra_edu in parsed_structured.get("_about_education_all", [])[1:4]:
                                    val = extra_edu.strip()[:200]
                                    val_low = val.lower()
                                    if not val:
                                        continue
                                    if val_low in {"university", "school", "college", "academy", "institute"}:
                                        continue
                                    if _re3.match(r'^(in\s+)?\d{4}$', val_low) or _re3.match(r'^school year\s*\d{4}$', val_low):
                                        continue
                                    # Reclassify job-title entries that were scraped into education as workplace.
                                    _edu_is_job = bool(_re3.match(
                                        r'^(owner|ceo|cto|coo|cfo|director|manager|founder|head of|vp |vice president'
                                        r'|president|chairman|officer|associate|senior|junior|lead)\b',
                                        val_low
                                    ))
                                    if _edu_is_job:
                                        _wk_key = ("workplace", val.lower())
                                        if _wk_key not in emitted_extra:
                                            emitted_extra.add(_wk_key)
                                            profile_pii.append({
                                                "type": "workplace",
                                                "value": val,
                                                "platform": platform,
                                                "platform_name": platform.capitalize(),
                                                "source": "about_page",
                                                "source_url": profile_url,
                                                "context": "Facebook About page - Work",
                                                "risk_level": "low",
                                            })
                                        continue
                                    dedup_key = ("education", val.lower())
                                    if dedup_key not in emitted_extra and val:
                                        emitted_extra.add(dedup_key)
                                        profile_pii.append({
                                            "type": "education",
                                            "value": val,
                                            "platform": platform,
                                            "platform_name": platform.capitalize(),
                                            "source": "about_page",
                                            "source_url": profile_url,
                                            "context": "Facebook About page - Education",
                                            "risk_level": "low",
                                        })

                            # Ensure every PII item carries platform_name
                            for pii_item in profile_pii:
                                if not pii_item.get("platform_name"):
                                    pii_item["platform_name"] = platform.capitalize()
                                if not pii_item.get("platform"):
                                    pii_item["platform"] = platform

                            all_pii.extend(profile_pii)
                        
                        # Add to analyzed profiles
                        analyzed_profiles.append({
                            **profile,
                            "bio": profile_text[:500] if profile_text else None,
                            "posts": posts if scrape_posts else [],
                            "pii_found": profile_pii,
                            "pii_count": len(profile_pii)
                        })
                    else:
                        logger.warning(f"[Phase3] {platform} collect FAILED: {collect_result.get('error', 'unknown')}")
                        # Still add the profile to analyzed list so impersonation detection can use it
                        analyzed_profiles.append({
                            **profile,
                            "analysis_completed": False,
                            "analysis_error": collect_result.get("error", "Collection failed")
                        })
                        
                except Exception as e:
                    logger.error(f"Error analyzing profile: {e}")
                    # Still add the profile for impersonation detection
                    analyzed_profiles.append({
                        **profile,
                        "analysis_completed": False,
                        "analysis_error": str(e)
                    })
                    continue
            
            # Step 5: Detect impersonations (if enabled)
            # Pass ALL profiles from search results EXCEPT the ones the user
            # selected for analysis — those are the user's own accounts and
            # should never appear in the "possible impersonations" list.
            possible_impersonations = []
            if detect_impersonations:
                try:
                    # Build a set of selected profile IDs for fast lookup
                    selected_id_set = set(selected_profile_ids)

                    # Gather every profile from the original search results,
                    # but skip the ones the user explicitly selected.
                    all_search_profiles = []
                    for plat, profs in platform_results.items():
                        for p in profs:
                            pid = p.get("profile_id", "")
                            if pid in selected_id_set:
                                logger.info(f"[Phase3] Excluding selected profile '{pid}' from impersonation check")
                                continue
                            enriched = {**p, "platform": plat}
                            all_search_profiles.append(enriched)
                    
                    logger.info(f"[Phase3] Running impersonation detection on {len(all_search_profiles)} non-selected profiles for query '{original_identifier}'")
                    
                    impersonations = self.impersonation_detector.detect(
                        original_query=original_identifier,
                        profiles=all_search_profiles,
                        threshold=0.60  # 60% threshold
                    )
                    possible_impersonations = impersonations
                    logger.info(f"[Phase3] Impersonation detection: {len(impersonations)} found")
                except Exception as e:
                    logger.error(f"Impersonation detection failed: {e}")
            else:
                logger.info(f"[Phase3] Impersonation detection skipped: detect={detect_impersonations}")
            
            # Step 6: Calculate risk assessment
            risk_summary = self._calculate_risk_summary(all_pii)
            risk_score = self._calculate_risk_score(risk_summary, possible_impersonations)
            risk_level = self._determine_overall_risk(risk_summary, possible_impersonations)
            
            risk_assessment = {
                "overall_risk_score": risk_score,
                "overall_risk_level": risk_level,
                "risk_summary": risk_summary,
                "pii_count": len(all_pii),
                "impersonation_count": len(possible_impersonations),
                "platforms_analyzed": list(set(p.get("platform") for p in analyzed_profiles))
            }
            
            # Step 7: Generate recommendations
            recommendations = self._generate_analysis_recommendations(
                risk_assessment=risk_assessment,
                pii_items=all_pii,
                impersonations=possible_impersonations,
                profiles=analyzed_profiles
            )
            
            logger.info(f"✅ Phase 3 complete: Analyzed {len(analyzed_profiles)} profiles, "
                        f"PII items: {len(all_pii)}, Impersonations: {len(possible_impersonations)}")
            
            return {
                "search_id": search_id,
                "original_identifier": original_identifier,
                "analyzed_profiles": analyzed_profiles,
                "exposed_pii": all_pii,
                "possible_impersonations": possible_impersonations,
                "risk_assessment": risk_assessment,
                "recommendations": recommendations,
                "analysis_options": analysis_options
            }
            
        except Exception as e:
            logger.error(f"Error in analyze_selected_profiles: {e}")
            raise

    # =========================================================================
    # HELPER METHODS FOR TWO-PHASE WORKFLOW
    # =========================================================================

    def _contains_sinhala(self, text: str) -> bool:
        """Check if text contains Sinhala Unicode characters."""
        sinhala_range = range(0x0D80, 0x0DFF + 1)
        return any(ord(char) in sinhala_range for char in text)

    def _store_search_results(
        self,
        search_id: str,
        search_results: Dict[str, Any],
        identifier: str
    ) -> None:
        """Store search results temporarily for analysis phase."""
        if not hasattr(self, '_search_cache'):
            self._search_cache = {}
        
        self._search_cache[search_id] = {
            **search_results,
            "timestamp": datetime.now(),
            "identifier": identifier
        }
        
        logger.info(f"Stored search results for {search_id}")

    def _get_cached_search_results(self, search_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve cached search results."""
        if not hasattr(self, '_search_cache'):
            return None
        
        return self._search_cache.get(search_id)