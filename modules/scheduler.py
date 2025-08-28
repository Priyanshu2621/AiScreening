from __future__ import annotations
from datetime import datetime, timedelta, timezone
from typing import List, Dict, Any

def propose_slots(n: int = 3, duration_minutes: int = 60) -> List[Dict[str, Any]]:
    """Return n ISO UTC slots starting next business day at 10:00, 14:00, 17:00 UTC-ish."""
    now = datetime.now(timezone.utc)
    base_day = (now + timedelta(days=1)).replace(hour=10, minute=0, second=0, microsecond=0)
    offsets = [timedelta(hours=0), timedelta(hours=4), timedelta(hours=7)]
    slots: List[Dict[str, Any]] = []
    day = 0
    while len(slots) < n:
        for off in offsets:
            slot_dt = base_day + timedelta(days=day) + off
            slots.append({
                "datetime": slot_dt.isoformat(),
                "duration_minutes": duration_minutes,
                "interviewers": ["hiring_manager_1", "tech_lead_2"],
                "meeting_link": "https://meet.example.com/interview/auto"
            })
            if len(slots) >= n:
                break
        day += 1
    return slots
