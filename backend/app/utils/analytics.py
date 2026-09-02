"""
Analytics hooks — Event tracking for future analytics integration.

Events are structured for easy integration with analytics platforms.
No personal information is collected.
"""

import logging
from datetime import datetime
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)


# ── Event Definitions ──

def track_opportunity_view(
    opportunity_slug: str,
    opportunity_name: str,
    category: str,
    source: str = "organic",
) -> None:
    """Track when a user views an opportunity page."""
    _emit("opportunity_view", {
        "slug": opportunity_slug,
        "name": opportunity_name,
        "category": category,
        "source": source,
    })


def track_official_source_click(
    opportunity_slug: str,
    source_url: str,
    source_label: str,
) -> None:
    """Track when a user clicks an official source link."""
    _emit("official_source_click", {
        "slug": opportunity_slug,
        "source_url": source_url,
        "source_label": source_label,
    })


def track_matching_started(interests: list) -> None:
    """Track when a user starts the matching process."""
    _emit("matching_started", {
        "interests": interests,
    })


def track_matching_completed(
    interests: list,
    results_count: int,
    likely_matches: int,
) -> None:
    """Track when matching completes."""
    _emit("matching_completed", {
        "interests": interests,
        "results_count": results_count,
        "likely_matches": likely_matches,
    })


def track_guide_view(
    guide_slug: str,
    guide_title: str,
    category: Optional[str] = None,
) -> None:
    """Track when a user views a guide page."""
    _emit("guide_view", {
        "slug": guide_slug,
        "title": guide_title,
        "category": category,
    })


def track_category_view(
    category_slug: str,
    category_name: str,
) -> None:
    """Track when a user views a category page."""
    _emit("category_view", {
        "slug": category_slug,
        "name": category_name,
    })


def track_state_view(
    state_name: str,
) -> None:
    """Track when a user views a state page."""
    _emit("state_view", {
        "state": state_name,
    })


def track_education_view(
    level: str,
) -> None:
    """Track when a user views an education page."""
    _emit("education_view", {
        "level": level,
    })


def track_search(
    query: str,
    results_count: int,
) -> None:
    """Track when a user performs a search."""
    _emit("search", {
        "query": query,
        "results_count": results_count,
    })


def track_ad_slot_impression(slot_id: str, page: str) -> None:
    """Track when an ad slot is rendered (for AdSense preparation)."""
    _emit("ad_slot_impression", {
        "slot_id": slot_id,
        "page": page,
    })


def track_ad_slot_click(slot_id: str, page: str) -> None:
    """Track when an ad slot is clicked."""
    _emit("ad_slot_click", {
        "slot_id": slot_id,
        "page": page,
    })


# ── Internal Emitter ──

def _emit(event_name: str, data: Dict[str, Any]) -> None:
    """Emit an analytics event.

    In production, this would send to an analytics service.
    For now, it logs the event.
    """
    event = {
        "event": event_name,
        "timestamp": datetime.utcnow().isoformat(),
        "data": data,
    }
    logger.info(f"Analytics: {event_name} — {data}")
