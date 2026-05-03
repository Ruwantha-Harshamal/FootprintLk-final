"""
WebSocket Manager - Phase 5 Optimization

Provides real-time scan progress updates to frontend clients.

Features:
- Connection management
- Progress broadcasting
- Platform-specific status updates
- Error notifications
"""

import logging
import json
from typing import Dict, Set, Optional
from fastapi import WebSocket
from datetime import datetime

logger = logging.getLogger(__name__)


class ConnectionManager:
    """
    Manages WebSocket connections for real-time scan updates.
    
    Each scan gets a unique scan_id, and clients connect to receive
    progress updates for that specific scan.
    """
    
    def __init__(self):
        # Map: scan_id -> set of WebSocket connections
        self.active_connections: Dict[str, Set[WebSocket]] = {}
        
    async def connect(self, websocket: WebSocket, scan_id: str):
        """
        Accept and register a new WebSocket connection.
        
        Args:
            websocket: WebSocket connection
            scan_id: Scan ID to subscribe to
        """
        await websocket.accept()
        
        if scan_id not in self.active_connections:
            self.active_connections[scan_id] = set()
        
        self.active_connections[scan_id].add(websocket)
        logger.info(f"🔌 WebSocket connected for scan: {scan_id} (Total: {len(self.active_connections[scan_id])})")
        
        # Send initial connection confirmation
        await self.send_message(websocket, {
            "type": "connected",
            "scan_id": scan_id,
            "timestamp": datetime.now().isoformat()
        })
    
    def disconnect(self, websocket: WebSocket, scan_id: str):
        """
        Remove WebSocket connection.
        
        Args:
            websocket: WebSocket connection to remove
            scan_id: Scan ID it was subscribed to
        """
        if scan_id in self.active_connections:
            self.active_connections[scan_id].discard(websocket)
            
            # Clean up empty sets
            if not self.active_connections[scan_id]:
                del self.active_connections[scan_id]
            
            logger.info(f"🔌 WebSocket disconnected from scan: {scan_id}")
    
    async def send_message(self, websocket: WebSocket, message: dict):
        """
        Send message to a specific WebSocket.
        
        Args:
            websocket: Target WebSocket connection
            message: Message dict to send (will be JSON serialized)
        """
        try:
            await websocket.send_json(message)
        except Exception as e:
            logger.error(f"Error sending WebSocket message: {e}")
    
    async def broadcast(self, scan_id: str, message: dict):
        """
        Broadcast message to all connections subscribed to a scan.
        
        Args:
            scan_id: Scan ID to broadcast to
            message: Message dict to broadcast
        """
        if scan_id not in self.active_connections:
            return
        
        # Add timestamp if not present
        if "timestamp" not in message:
            message["timestamp"] = datetime.now().isoformat()
        
        # Send to all connected clients
        disconnected = set()
        for websocket in self.active_connections[scan_id]:
            try:
                await websocket.send_json(message)
            except Exception as e:
                logger.error(f"Error broadcasting to WebSocket: {e}")
                disconnected.add(websocket)
        
        # Remove disconnected websockets
        for websocket in disconnected:
            self.disconnect(websocket, scan_id)
    
    # High-level progress update methods
    
    async def send_scan_started(self, scan_id: str, platforms: list, identifier: str):
        """Send scan started notification."""
        await self.broadcast(scan_id, {
            "type": "scan_started",
            "scan_id": scan_id,
            "identifier": identifier,
            "platforms": platforms,
            "total_platforms": len(platforms),
            "message": f"Starting scan for '{identifier}' across {len(platforms)} platform(s)"
        })
    
    async def send_platform_progress(self, scan_id: str, platform: str, status: str, 
                                    profiles_found: int = 0, message: Optional[str] = None):
        """
        Send platform-specific progress update.
        
        Args:
            scan_id: Scan ID
            platform: Platform name (instagram, facebook, etc.)
            status: Status (searching, scraping, complete, error)
            profiles_found: Number of profiles found
            message: Optional status message
        """
        await self.broadcast(scan_id, {
            "type": "platform_progress",
            "scan_id": scan_id,
            "platform": platform,
            "status": status,
            "profiles_found": profiles_found,
            "message": message or f"{platform}: {status}"
        })
    
    async def send_pii_extraction_progress(self, scan_id: str, profiles_processed: int, 
                                          total_profiles: int, pii_count: int):
        """Send PII extraction progress."""
        progress = int((profiles_processed / total_profiles) * 100) if total_profiles > 0 else 0
        
        await self.broadcast(scan_id, {
            "type": "pii_extraction",
            "scan_id": scan_id,
            "profiles_processed": profiles_processed,
            "total_profiles": total_profiles,
            "pii_items_found": pii_count,
            "progress": progress,
            "message": f"Extracting PII: {profiles_processed}/{total_profiles} profiles ({progress}%)"
        })
    
    async def send_entity_correlation_progress(self, scan_id: str, status: str):
        """Send entity correlation progress."""
        await self.broadcast(scan_id, {
            "type": "entity_correlation",
            "scan_id": scan_id,
            "status": status,
            "message": f"Entity correlation: {status}"
        })
    
    async def send_scan_complete(self, scan_id: str, results_summary: dict):
        """
        Send scan completion notification with summary.
        
        Args:
            scan_id: Scan ID
            results_summary: Summary of results (profiles, PII, risk, etc.)
        """
        await self.broadcast(scan_id, {
            "type": "scan_complete",
            "scan_id": scan_id,
            "summary": results_summary,
            "message": "Scan completed successfully"
        })
    
    async def send_error(self, scan_id: str, error: str, platform: Optional[str] = None):
        """
        Send error notification.
        
        Args:
            scan_id: Scan ID
            error: Error message
            platform: Optional platform where error occurred
        """
        await self.broadcast(scan_id, {
            "type": "error",
            "scan_id": scan_id,
            "platform": platform,
            "error": error,
            "message": f"Error: {error}"
        })
    
    def get_connection_count(self, scan_id: str) -> int:
        """Get number of active connections for a scan."""
        return len(self.active_connections.get(scan_id, set()))
    
    def get_total_connections(self) -> int:
        """Get total number of active WebSocket connections."""
        return sum(len(connections) for connections in self.active_connections.values())
    
    def get_active_scans(self) -> list:
        """Get list of scan IDs with active connections."""
        return list(self.active_connections.keys())


# Global connection manager instance
manager = ConnectionManager()


def get_connection_manager() -> ConnectionManager:
    """Get global WebSocket connection manager."""
    return manager
