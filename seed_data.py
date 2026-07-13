"""
Run once to create a demo user + sample data so /dashboard has something
real to show in Postman.

    python seed_data.py
"""
from datetime import datetime, timedelta

from database import Base, engine, SessionLocal
from models import User, Email, Meeting, ChatConversation, DriveFile, Notification
from auth import get_password_hash

Base.metadata.create_all(bind=engine)

db = SessionLocal()

DEMO_EMAIL = "parvin@stackly.com"
DEMO_PASSWORD = "Test@1234"

user = db.query(User).filter(User.email == DEMO_EMAIL).first()
if not user:
    user = User(
        name="Parvin",
        email=DEMO_EMAIL,
        hashed_password=get_password_hash(DEMO_PASSWORD),
        designation="Full Stack Developer",
        avatar_url=None,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    print(f"Created demo user: {DEMO_EMAIL} / {DEMO_PASSWORD}")
else:
    print(f"Demo user already exists: {DEMO_EMAIL}")

now = datetime.now()

# Only seed activity data if none exists yet, so re-running is safe
if db.query(Email).filter(Email.user_id == user.id).count() == 0:
    db.add_all([
        Email(user_id=user.id, sender_name="Karthik", sender_email="karthik@stackly.com",
              subject="UAT checklist for EmailIntern", snippet="Please review before Friday",
              is_read=False, received_at=now - timedelta(minutes=10)),
        Email(user_id=user.id, sender_name="HR Stackly", sender_email="hr@stackly.com",
              subject="Appraisal cycle - September", snippet="Fill out self-review form",
              is_read=False, received_at=now - timedelta(hours=2)),
        Email(user_id=user.id, sender_name="Jenkins CI", sender_email="ci@stackly.com",
              subject="Build #482 passed", snippet="EmailIntern backend build succeeded",
              is_read=True, received_at=now - timedelta(hours=5)),
        Email(user_id=user.id, sender_name="Hope AI", sender_email="noreply@hopeai.com",
              subject="New module unlocked: LangChain", snippet="Continue your learning path",
              is_read=False, received_at=now - timedelta(days=1)),
        Email(user_id=user.id, sender_name="Drive Bot", sender_email="drive@stackly.com",
              subject="File shared with you", snippet="Calendar_API_spec.docx",
              is_read=True, received_at=now - timedelta(days=2)),
    ])

    db.add_all([
        Meeting(user_id=user.id, title="Sprint Standup", location="Zoom",
                start_time=now + timedelta(hours=1), end_time=now + timedelta(hours=1, minutes=30),
                organizer_name="Team Lead"),
        Meeting(user_id=user.id, title="DevOps Review", location="Conference Room 2",
                start_time=now + timedelta(hours=3), end_time=now + timedelta(hours=4),
                organizer_name="DevOps Team"),
        Meeting(user_id=user.id, title="Yesterday's Retro", location="Zoom",
                start_time=now - timedelta(days=1), end_time=now - timedelta(days=1, hours=-1),
                organizer_name="Team Lead"),
    ])

    db.add_all([
        ChatConversation(user_id=user.id, participant_name="Dev Team", participant_avatar=None,
                          last_message="Pushed the Rename API fix", is_group=True,
                          unread_count=3, last_activity=now - timedelta(minutes=5)),
        ChatConversation(user_id=user.id, participant_name="Karthik", participant_avatar=None,
                          last_message="Can you check BUG_INB_069?", is_group=False,
                          unread_count=1, last_activity=now - timedelta(minutes=40)),
        ChatConversation(user_id=user.id, participant_name="Hope AI Batchmates", participant_avatar=None,
                          last_message="Affinity Propagation notes shared", is_group=True,
                          unread_count=0, last_activity=now - timedelta(hours=6)),
    ])

    db.add_all([
        DriveFile(user_id=user.id, file_name="Calendar_API_spec.docx", file_type="docx",
                  file_size_kb=340, file_url="/files/1", last_accessed_at=now - timedelta(minutes=20)),
        DriveFile(user_id=user.id, file_name="Resume_Parvin_2026.pdf", file_type="pdf",
                  file_size_kb=180, file_url="/files/2", last_accessed_at=now - timedelta(hours=1)),
        DriveFile(user_id=user.id, file_name="Affinity_Propagation.pptx", file_type="pptx",
                  file_size_kb=920, file_url="/files/3", last_accessed_at=now - timedelta(days=1)),
    ])

    db.add_all([
        Notification(user_id=user.id, title="New comment on your PR", message="Review requested",
                     is_read=False, created_at=now - timedelta(minutes=15)),
        Notification(user_id=user.id, title="Meeting starting soon", message="Sprint Standup in 1 hour",
                     is_read=False, created_at=now - timedelta(minutes=30)),
        Notification(user_id=user.id, title="Build succeeded", message="Build #482 passed",
                     is_read=True, created_at=now - timedelta(hours=5)),
    ])

    db.commit()
    print("Seeded sample emails, meetings, chats, files and notifications.")
else:
    print("Sample data already exists, skipping.")

db.close()
