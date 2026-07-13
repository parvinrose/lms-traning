from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, List


class RegisterRequest(BaseModel):
    name: str
    email: EmailStr
    password: str
    designation: str | None = None


class LoginRequest(BaseModel):
    email: str
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserProfileOut(BaseModel):
    id: int
    name: str
    email: str
    avatar_url: Optional[str] = None
    designation: Optional[str] = None

    class Config:
        from_attributes = True


class EmailOut(BaseModel):
    id: int
    sender_name: str
    subject: str
    snippet: Optional[str] = None
    is_read: bool
    received_at: datetime

    class Config:
        from_attributes = True


class MeetingOut(BaseModel):
    id: int
    title: str
    location: Optional[str] = None
    start_time: datetime
    end_time: datetime
    organizer_name: Optional[str] = None

    class Config:
        from_attributes = True


class ChatConversationOut(BaseModel):
    id: int
    participant_name: str
    participant_avatar: Optional[str] = None
    last_message: Optional[str] = None
    is_group: bool
    unread_count: int
    last_activity: datetime

    class Config:
        from_attributes = True


class DriveFileOut(BaseModel):
    id: int
    file_name: str
    file_type: Optional[str] = None
    file_size_kb: Optional[int] = None
    file_url: Optional[str] = None
    last_accessed_at: datetime

    class Config:
        from_attributes = True


class DashboardOut(BaseModel):
    greeting: str
    user: UserProfileOut
    unread_email_count: int
    today_meeting_count: int
    unread_notification_count: int
    latest_emails: List[EmailOut] = []
    latest_chats: List[ChatConversationOut] = []
    recent_files: List[DriveFileOut] = []
    today_meetings: List[MeetingOut] = []
