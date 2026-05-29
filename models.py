from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class BlockedUsers(Base):
    __tablename__ = "blocked_users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    blocker_id = Column(Integer)
    blocked_id = Column(Integer)
    blocked_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class CallParticipants(Base):
    __tablename__ = "call_participants"

    id = Column(Integer, primary_key=True, autoincrement=True)
    call_id = Column(Integer)
    user_id = Column(Integer)
    joined_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    left_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    is_muted = Column(Integer)
    is_video_on = Column(Integer)


class Calls(Base):
    __tablename__ = "calls"

    id = Column(Integer, primary_key=True, autoincrement=True)
    conversation_id = Column(Integer)
    initiated_by = Column(Integer)
    call_type = Column(String)
    status = Column(String)
    started_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    ended_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    duration_seconds = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ConversationMembers(Base):
    __tablename__ = "conversation_members"

    id = Column(Integer, primary_key=True, autoincrement=True)
    conversation_id = Column(Integer)
    user_id = Column(Integer)
    role = Column(String)
    joined_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    muted_until_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Conversations(Base):
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    type = Column(String)
    group_name = Column(String, nullable=True)
    group_avatar_url = Column(String, nullable=True)
    group_description = Column(String, nullable=True)
    created_by = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class MessageReactions(Base):
    __tablename__ = "message_reactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    message_id = Column(Integer)
    user_id = Column(Integer)
    emoji = Column(String)
    reacted_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Messages(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    conversation_id = Column(Integer)
    sender_id = Column(Integer)
    content_type = Column(String)
    content = Column(String, nullable=True)
    media_url = Column(String, nullable=True)
    reply_to_message_id = Column(Integer, nullable=True)
    status = Column(String)
    is_edited = Column(Integer)
    edited_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    deleted_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    sent_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class NotificationSettings(Base):
    __tablename__ = "notification_settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    messages_enabled = Column(Integer)
    group_messages_enabled = Column(Integer)
    calls_enabled = Column(Integer)
    status_updates_enabled = Column(Integer)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class OtpVerifications(Base):
    __tablename__ = "otp_verifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    otp_code = Column(String)
    purpose = Column(String)
    is_used = Column(Integer)
    expires_at_dt = Column(DateTime, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Profiles(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    display_name = Column(String)
    avatar_url = Column(String, nullable=True)
    about_bio = Column(String, nullable=True)
    is_online = Column(Integer)
    last_seen_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StatusViews(Base):
    __tablename__ = "status_views"

    id = Column(Integer, primary_key=True, autoincrement=True)
    status_id = Column(Integer)
    viewer_id = Column(Integer)
    viewed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Statuses(Base):
    __tablename__ = "statuses"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    content_type = Column(String)
    content = Column(String, nullable=True)
    background_color = Column(String, nullable=True)
    expires_at_dt = Column(DateTime, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserPrivacySettings(Base):
    __tablename__ = "user_privacy_settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    last_seen_visibility = Column(String)
    profile_photo_visibility = Column(String)
    read_receipts_enabled = Column(Integer)
    online_status_visible = Column(Integer)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


