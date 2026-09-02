"""
Deadline Service — Date classification for opportunities.

Classifies opportunity deadlines into human-readable statuses.
Uses Indian Standard Time (IST) for consistency with government deadlines.
"""

from datetime import date, datetime, timedelta, timezone

# IST offset: UTC+5:30
IST = timezone(timedelta(hours=5, minutes=30))

# Deadline classification constants
STATUS_OPEN = "open"
STATUS_UPCOMING = "upcoming"
STATUS_CLOSING_SOON = "closing_soon"
STATUS_CLOSED = "closed"
STATUS_DATE_UNKNOWN = "date_unknown"

# Thresholds
CLOSING_SOON_DAYS = 7


def get_today_ist() -> date:
    """Get today's date in Indian Standard Time."""
    return datetime.now(IST).date()


def classify_deadline(
    opening_date: date | None = None,
    closing_date: date | None = None,
    exam_date: date | None = None,
) -> dict:
    """
    Classify the deadline status of an opportunity.
    
    Args:
        opening_date: When applications open
        closing_date: When applications close
        exam_date: When the exam occurs (for exams)
        
    Returns:
        dict with:
            - status: One of open, upcoming, closing_soon, closed, date_unknown
            - label: Human-readable label
            - detail: Additional detail string
            - days_remaining: Days until closing (or None)
            - is_tentative: Whether dates are confirmed
    """
    today = get_today_ist()
    
    # No dates at all
    if not opening_date and not closing_date and not exam_date:
        return {
            "status": STATUS_DATE_UNKNOWN,
            "label": "Dates not announced",
            "detail": "Application dates have not been announced yet. Check the official website for updates.",
            "days_remaining": None,
            "is_tentative": False,
        }
    
    # Has closing date — classify based on closing
    if closing_date:
        days_remaining = (closing_date - today).days
        
        if days_remaining < 0:
            return {
                "status": STATUS_CLOSED,
                "label": "Closed",
                "detail": f"Applications closed on {closing_date.strftime('%d %b %Y')}.",
                "days_remaining": days_remaining,
                "is_tentative": False,
            }
        elif days_remaining == 0:
            return {
                "status": STATUS_CLOSING_SOON,
                "label": "Closing today",
                "detail": "Last day to apply!",
                "days_remaining": 0,
                "is_tentative": False,
            }
        elif days_remaining <= CLOSING_SOON_DAYS:
            return {
                "status": STATUS_CLOSING_SOON,
                "label": f"Closes in {days_remaining} day{'s' if days_remaining != 1 else ''}",
                "detail": f"Applications close on {closing_date.strftime('%d %b %Y')}.",
                "days_remaining": days_remaining,
                "is_tentative": False,
            }
        else:
            # Check if applications have opened
            if opening_date and today < opening_date:
                return {
                    "status": STATUS_UPCOMING,
                    "label": "Upcoming",
                    "detail": f"Applications open on {opening_date.strftime('%d %b %Y')}.",
                    "days_remaining": days_remaining,
                    "is_tentative": False,
                }
            else:
                return {
                    "status": STATUS_OPEN,
                    "label": "Open",
                    "detail": f"Applications close on {closing_date.strftime('%d %b %Y')} ({days_remaining} days left).",
                    "days_remaining": days_remaining,
                    "is_tentative": False,
                }
    
    # Has opening date but no closing date
    if opening_date:
        if today < opening_date:
            return {
                "status": STATUS_UPCOMING,
                "label": "Upcoming",
                "detail": f"Applications open on {opening_date.strftime('%d %b %Y')}.",
                "days_remaining": None,
                "is_tentative": False,
            }
        else:
            return {
                "status": STATUS_OPEN,
                "label": "Open (deadline not announced)",
                "detail": "Applications are open. Check the official website for the deadline.",
                "days_remaining": None,
                "is_tentative": False,
            }
    
    # Only exam date
    if exam_date:
        days_until_exam = (exam_date - today).days
        if days_until_exam < 0:
            return {
                "status": STATUS_CLOSED,
                "label": "Exam completed",
                "detail": f"Exam was held on {exam_date.strftime('%d %b %Y')}.",
                "days_remaining": None,
                "is_tentative": False,
            }
        else:
            return {
                "status": STATUS_OPEN,
                "label": "Exam scheduled",
                "detail": f"Exam date: {exam_date.strftime('%d %b %Y')}. Check official website for application dates.",
                "days_remaining": None,
                "is_tentative": False,
            }
    
    return {
        "status": STATUS_DATE_UNKNOWN,
        "label": "Dates not available",
        "detail": "Date information is not available. Check the official website.",
        "days_remaining": None,
        "is_tentative": False,
    }


def get_deadline_badge_class(status: str) -> str:
    """Return CSS badge class for deadline status."""
    return {
        STATUS_OPEN: "badge--open",
        STATUS_UPCOMING: "badge--upcoming",
        STATUS_CLOSING_SOON: "badge--closing-soon",
        STATUS_CLOSED: "badge--closed",
        STATUS_DATE_UNKNOWN: "badge--unknown",
    }.get(status, "badge--unknown")
