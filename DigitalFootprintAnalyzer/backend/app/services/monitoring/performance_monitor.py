"""
Performance Monitoring - Phase 5 Optimization

Tracks and reports performance metrics for the Digital Footprint Analyzer.

Metrics tracked:
- Scan duration by platform
- Cache hit/miss rates
- PII extraction speed
- Entity correlation time
- Overall scan performance
"""

import time
import logging
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from collections import defaultdict, deque
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class ScanMetrics:
    """Metrics for a single scan operation."""
    scan_id: str
    start_time: float
    end_time: Optional[float] = None
    platforms: List[str] = field(default_factory=list)
    platform_times: Dict[str, float] = field(default_factory=dict)
    profiles_found: int = 0
    pii_items: int = 0
    cache_hits: int = 0
    cache_misses: int = 0
    pii_extraction_time: float = 0.0
    entity_correlation_time: float = 0.0
    
    @property
    def duration(self) -> float:
        """Total scan duration in seconds."""
        if self.end_time:
            return self.end_time - self.start_time
        return time.time() - self.start_time
    
    @property
    def cache_hit_rate(self) -> float:
        """Cache hit rate as percentage."""
        total = self.cache_hits + self.cache_misses
        if total == 0:
            return 0.0
        return (self.cache_hits / total) * 100


class PerformanceMonitor:
    """
    Monitors and tracks performance metrics across all scans.
    
    Features:
    - Real-time metric collection
    - Historical data (last 100 scans)
    - Aggregate statistics
    - Performance reports
    """
    
    def __init__(self, max_history: int = 100):
        """
        Initialize performance monitor.
        
        Args:
            max_history: Maximum number of scan metrics to keep in history
        """
        self.max_history = max_history
        self.active_scans: Dict[str, ScanMetrics] = {}
        self.scan_history: deque = deque(maxlen=max_history)
        
        # Aggregate counters
        self.total_scans = 0
        self.total_duration = 0.0
        self.total_platforms_scanned = 0
        self.total_profiles_found = 0
        self.total_pii_items = 0
        self.total_cache_hits = 0
        self.total_cache_misses = 0
        
        # Platform-specific metrics
        self.platform_metrics: Dict[str, Dict] = defaultdict(lambda: {
            "scan_count": 0,
            "total_time": 0.0,
            "total_profiles": 0,
            "success_count": 0,
            "error_count": 0
        })
        
        logger.info("📊 Performance Monitor initialized")
    
    def start_scan(self, scan_id: str, platforms: List[str]):
        """
        Start tracking a new scan.
        
        Args:
            scan_id: Unique scan identifier
            platforms: List of platforms being scanned
        """
        metrics = ScanMetrics(
            scan_id=scan_id,
            start_time=time.time(),
            platforms=platforms
        )
        self.active_scans[scan_id] = metrics
        logger.debug(f"📊 Started tracking scan: {scan_id}")
    
    def record_platform_time(self, scan_id: str, platform: str, duration: float, 
                            profiles_found: int, success: bool):
        """
        Record platform scan timing.
        
        Args:
            scan_id: Scan identifier
            platform: Platform name
            duration: Time taken in seconds
            profiles_found: Number of profiles found
            success: Whether scan succeeded
        """
        if scan_id in self.active_scans:
            self.active_scans[scan_id].platform_times[platform] = duration
            
            # Update platform metrics
            self.platform_metrics[platform]["scan_count"] += 1
            self.platform_metrics[platform]["total_time"] += duration
            self.platform_metrics[platform]["total_profiles"] += profiles_found
            
            if success:
                self.platform_metrics[platform]["success_count"] += 1
            else:
                self.platform_metrics[platform]["error_count"] += 1
            
            logger.debug(f"📊 {platform} scan: {duration:.2f}s, {profiles_found} profiles")
    
    def record_cache_hit(self, scan_id: str):
        """Record a cache hit."""
        if scan_id in self.active_scans:
            self.active_scans[scan_id].cache_hits += 1
            self.total_cache_hits += 1
    
    def record_cache_miss(self, scan_id: str):
        """Record a cache miss."""
        if scan_id in self.active_scans:
            self.active_scans[scan_id].cache_misses += 1
            self.total_cache_misses += 1
    
    def record_pii_extraction(self, scan_id: str, duration: float, pii_count: int):
        """
        Record PII extraction metrics.
        
        Args:
            scan_id: Scan identifier
            duration: Time taken in seconds
            pii_count: Number of PII items extracted
        """
        if scan_id in self.active_scans:
            self.active_scans[scan_id].pii_extraction_time = duration
            self.active_scans[scan_id].pii_items = pii_count
            logger.debug(f"📊 PII extraction: {duration:.2f}s, {pii_count} items")
    
    def record_entity_correlation(self, scan_id: str, duration: float):
        """
        Record entity correlation timing.
        
        Args:
            scan_id: Scan identifier
            duration: Time taken in seconds
        """
        if scan_id in self.active_scans:
            self.active_scans[scan_id].entity_correlation_time = duration
            logger.debug(f"📊 Entity correlation: {duration:.2f}s")
    
    def end_scan(self, scan_id: str, profiles_found: int, pii_items: int):
        """
        Complete scan tracking and move to history.
        
        Args:
            scan_id: Scan identifier
            profiles_found: Total profiles found
            pii_items: Total PII items extracted
        """
        if scan_id not in self.active_scans:
            return
        
        metrics = self.active_scans[scan_id]
        metrics.end_time = time.time()
        metrics.profiles_found = profiles_found
        metrics.pii_items = pii_items
        
        # Update aggregate stats
        self.total_scans += 1
        self.total_duration += metrics.duration
        self.total_platforms_scanned += len(metrics.platforms)
        self.total_profiles_found += profiles_found
        self.total_pii_items += pii_items
        
        # Move to history
        self.scan_history.append(metrics)
        del self.active_scans[scan_id]
        
        logger.info(f"📊 Scan {scan_id} complete: {metrics.duration:.2f}s, "
                   f"{profiles_found} profiles, {pii_items} PII items")
    
    def get_scan_metrics(self, scan_id: str) -> Optional[ScanMetrics]:
        """Get metrics for a specific scan."""
        # Check active scans
        if scan_id in self.active_scans:
            return self.active_scans[scan_id]
        
        # Check history
        for metrics in self.scan_history:
            if metrics.scan_id == scan_id:
                return metrics
        
        return None
    
    def get_aggregate_stats(self) -> Dict:
        """Get aggregate performance statistics."""
        avg_duration = self.total_duration / self.total_scans if self.total_scans > 0 else 0
        avg_profiles = self.total_profiles_found / self.total_scans if self.total_scans > 0 else 0
        avg_pii = self.total_pii_items / self.total_scans if self.total_scans > 0 else 0
        
        total_cache_requests = self.total_cache_hits + self.total_cache_misses
        cache_hit_rate = (self.total_cache_hits / total_cache_requests * 100) if total_cache_requests > 0 else 0
        
        return {
            "total_scans": self.total_scans,
            "active_scans": len(self.active_scans),
            "avg_scan_duration": round(avg_duration, 2),
            "total_platforms_scanned": self.total_platforms_scanned,
            "total_profiles_found": self.total_profiles_found,
            "avg_profiles_per_scan": round(avg_profiles, 2),
            "total_pii_items": self.total_pii_items,
            "avg_pii_per_scan": round(avg_pii, 2),
            "cache_hit_rate": round(cache_hit_rate, 2),
            "cache_hits": self.total_cache_hits,
            "cache_misses": self.total_cache_misses
        }
    
    def get_platform_stats(self) -> Dict:
        """Get per-platform performance statistics."""
        stats = {}
        
        for platform, metrics in self.platform_metrics.items():
            scan_count = metrics["scan_count"]
            if scan_count == 0:
                continue
            
            avg_time = metrics["total_time"] / scan_count
            avg_profiles = metrics["total_profiles"] / scan_count
            success_rate = (metrics["success_count"] / scan_count) * 100
            
            stats[platform] = {
                "scan_count": scan_count,
                "avg_duration": round(avg_time, 2),
                "avg_profiles": round(avg_profiles, 2),
                "success_rate": round(success_rate, 2),
                "total_profiles": metrics["total_profiles"],
                "success_count": metrics["success_count"],
                "error_count": metrics["error_count"]
            }
        
        return stats
    
    def get_recent_scans(self, count: int = 10) -> List[Dict]:
        """
        Get metrics for recent scans.
        
        Args:
            count: Number of recent scans to return
        
        Returns:
            List of scan metric dictionaries
        """
        recent = list(self.scan_history)[-count:]
        return [
            {
                "scan_id": m.scan_id,
                "duration": round(m.duration, 2),
                "platforms": m.platforms,
                "profiles_found": m.profiles_found,
                "pii_items": m.pii_items,
                "cache_hit_rate": round(m.cache_hit_rate, 2),
                "pii_extraction_time": round(m.pii_extraction_time, 2),
                "entity_correlation_time": round(m.entity_correlation_time, 2)
            }
            for m in recent
        ]
    
    def generate_report(self) -> str:
        """Generate a formatted performance report."""
        agg_stats = self.get_aggregate_stats()
        platform_stats = self.get_platform_stats()
        
        report = [
            "=" * 80,
            "📊 PERFORMANCE REPORT",
            "=" * 80,
            "",
            "Aggregate Statistics:",
            f"  Total Scans: {agg_stats['total_scans']}",
            f"  Active Scans: {agg_stats['active_scans']}",
            f"  Avg Scan Duration: {agg_stats['avg_scan_duration']}s",
            f"  Total Profiles Found: {agg_stats['total_profiles_found']} ({agg_stats['avg_profiles_per_scan']}/scan)",
            f"  Total PII Items: {agg_stats['total_pii_items']} ({agg_stats['avg_pii_per_scan']}/scan)",
            f"  Cache Hit Rate: {agg_stats['cache_hit_rate']}%",
            "",
            "Platform Statistics:",
        ]
        
        for platform, stats in sorted(platform_stats.items()):
            report.extend([
                f"  {platform.upper()}:",
                f"    Scans: {stats['scan_count']}",
                f"    Avg Duration: {stats['avg_duration']}s",
                f"    Avg Profiles: {stats['avg_profiles']}",
                f"    Success Rate: {stats['success_rate']}%",
                ""
            ])
        
        report.append("=" * 80)
        return "\n".join(report)


# Global performance monitor instance
_monitor_instance: Optional[PerformanceMonitor] = None


def get_performance_monitor() -> PerformanceMonitor:
    """Get or create global performance monitor instance."""
    global _monitor_instance
    if _monitor_instance is None:
        _monitor_instance = PerformanceMonitor()
    return _monitor_instance
