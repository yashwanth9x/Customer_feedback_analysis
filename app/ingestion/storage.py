# app/ingestion/storage.py
from typing import Dict, List, Optional
import threading
from datetime import datetime

# Thread-safe in-memory storage
INGESTED_DATA: Dict[str, List[dict]] = {}
_lock = threading.Lock()

def store_feedback(tenant: str, items: List[dict]) -> int:
    """
    Store feedback items for a tenant
    
    Args:
        tenant: Tenant identifier
        items: List of processed feedback items
        
    Returns:
        Number of items stored
    """
    if not tenant or not items:
        return 0
        
    with _lock:
        if tenant not in INGESTED_DATA:
            INGESTED_DATA[tenant] = []
        
        # Add timestamp if not present
        for item in items:
            if "stored_at" not in item:
                item["stored_at"] = datetime.utcnow().isoformat()
        
        INGESTED_DATA[tenant].extend(items)
        return len(items)

def get_feedback(tenant: str, limit: Optional[int] = None) -> List[dict]:
    """
    Retrieve feedback for a tenant
    
    Args:
        tenant: Tenant identifier
        limit: Maximum number of items to return
        
    Returns:
        List of feedback items
    """
    with _lock:
        items = INGESTED_DATA.get(tenant, [])
        if limit:
            return items[-limit:]  # Return most recent items
        return items.copy()

def get_feedback_count(tenant: str) -> int:
    """Get count of feedback items for a tenant"""
    with _lock:
        return len(INGESTED_DATA.get(tenant, []))

def get_all_tenants() -> List[str]:
    """Get list of all tenants"""
    with _lock:
        return list(INGESTED_DATA.keys())

def clear_tenant_data(tenant: str) -> bool:
    """Clear all data for a tenant"""
    with _lock:
        if tenant in INGESTED_DATA:
            del INGESTED_DATA[tenant]
            return True
        return False

def get_stats() -> Dict[str, int]:
    """Get storage statistics"""
    with _lock:
        return {
            "total_tenants": len(INGESTED_DATA),
            "total_items": sum(len(items) for items in INGESTED_DATA.values()),
            "tenant_breakdown": {
                tenant: len(items) 
                for tenant, items in INGESTED_DATA.items()
            }
        }