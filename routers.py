from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta

from database import get_db
from auth import get_current_user
from models import User, Email, Meeting, ChatConversation, DriveFile, Notification
from schemas import DashboardOut
from settings import DASHBOARD_RECENT_LIMIT

router = APIRouter(prefix="/dashboard", tags=["Home Dashboard"])


def get_greeting(now: datetime) -> str:
    hour = now.hour
    if 5 <= hour < 12:
        return "Good Morning"
    elif 12 <= hour < 17:
        return "Good Afternoon"
    else:
        return "Good Evening"


@router.get("", response_model=DashboardOut)
def get_home_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Aggregated Home Dashboard endpoint.
    Combines Email, Calendar, Chat, Drive and Notification data
    in a single call to minimize frontend round-trips.
    """
    now = datetime.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = today_start + timedelta(days=1)

    # ---------- Counts (lightweight, indexed queries) ----------
    unread_email_count = (
        db.query(func.count(Email.id))
        .filter(Email.user_id == current_user.id, Email.is_read.is_(False))
        .scalar() or 0
    )

    today_meeting_count = (
        db.query(func.count(Meeting.id))
        .filter(
            Meeting.user_id == current_user.id,
            Meeting.start_time >= today_start,
            Meeting.start_time < today_end,
        )
        .scalar() or 0
    )

    unread_notification_count = (
        db.query(func.count(Notification.id))
        .filter(Notification.user_id == current_user.id, Notification.is_read.is_(False))
        .scalar() or 0
    )

    # ---------- Latest 5 emails ----------
    latest_emails = (
        db.query(Email)
        .filter(Email.user_id == current_user.id)
        .order_by(Email.received_at.desc())
        .limit(DASHBOARD_RECENT_LIMIT)
        .all()
    )

    # ---------- Latest 5 chat conversations ----------
    latest_chats = (
        db.query(ChatConversation)
        .filter(ChatConversation.user_id == current_user.id)
        .order_by(ChatConversation.last_activity.desc())
        .limit(DASHBOARD_RECENT_LIMIT)
        .all()
    )

    # ---------- Latest 5 recently accessed files ----------
    recent_files = (
        db.query(DriveFile)
        .filter(DriveFile.user_id == current_user.id)
        .order_by(DriveFile.last_accessed_at.desc())
        .limit(DASHBOARD_RECENT_LIMIT)
        .all()
    )

    # ---------- Today's upcoming meetings (from now onwards) ----------
    today_meetings = (
        db.query(Meeting)
        .filter(
            Meeting.user_id == current_user.id,
            Meeting.start_time >= now,
            Meeting.start_time < today_end,
        )
        .order_by(Meeting.start_time.asc())
        .all()
    )

    return DashboardOut(
        greeting=get_greeting(now),
        user=current_user,
        unread_email_count=unread_email_count,
        today_meeting_count=today_meeting_count,
        unread_notification_count=unread_notification_count,
        latest_emails=latest_emails,
        latest_chats=latest_chats,
        recent_files=recent_files,
        today_meetings=today_meetings,
    )
