from sqlalchemy import (
    Column, Integer, String, Boolean, DateTime, ForeignKey, Text, Index
)
from sqlalchemy.orm import relationship
from datetime import datetime

from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    email = Column(String(150), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    avatar_url = Column(String(255), nullable=True)
    designation = Column(String(150), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class Email(Base):
    __tablename__ = "emails"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    sender_name = Column(String(150), nullable=False)
    sender_email = Column(String(150), nullable=False)
    subject = Column(String(255), nullable=False)
    snippet = Column(String(500), nullable=True)
    is_read = Column(Boolean, default=False, index=True)
    received_at = Column(DateTime, default=datetime.utcnow, index=True)

    user = relationship("User")

    # Speeds up "unread count" + "latest emails" queries for a user
    __table_args__ = (
        Index("ix_emails_user_read", "user_id", "is_read"),
        Index("ix_emails_user_received", "user_id", "received_at"),
    )


class Meeting(Base):
    __tablename__ = "meetings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(255), nullable=False)
    location = Column(String(255), nullable=True)
    start_time = Column(DateTime, nullable=False, index=True)
    end_time = Column(DateTime, nullable=False)
    organizer_name = Column(String(150), nullable=True)

    user = relationship("User")

    __table_args__ = (
        Index("ix_meetings_user_start", "user_id", "start_time"),
    )


class ChatConversation(Base):
    __tablename__ = "chat_conversations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    participant_name = Column(String(150), nullable=False)
    participant_avatar = Column(String(255), nullable=True)
    last_message = Column(String(500), nullable=True)
    is_group = Column(Boolean, default=False)
    unread_count = Column(Integer, default=0)
    last_activity = Column(DateTime, default=datetime.utcnow, index=True)

    user = relationship("User")

    __table_args__ = (
        Index("ix_chat_user_activity", "user_id", "last_activity"),
    )


class DriveFile(Base):
    __tablename__ = "drive_files"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    file_name = Column(String(255), nullable=False)
    file_type = Column(String(50), nullable=True)
    file_size_kb = Column(Integer, nullable=True)
    file_url = Column(String(500), nullable=True)
    last_accessed_at = Column(DateTime, default=datetime.utcnow, index=True)

    user = relationship("User")

    __table_args__ = (
        Index("ix_drive_user_accessed", "user_id", "last_accessed_at"),
    )


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=True)
    is_read = Column(Boolean, default=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)

    user = relationship("User")

    __table_args__ = (
        Index("ix_notif_user_read", "user_id", "is_read"),
    )
