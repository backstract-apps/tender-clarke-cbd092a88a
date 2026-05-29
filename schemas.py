from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class BlockedUsers(BaseModel):
    blocker_id: int
    blocked_id: int
    blocked_at_dt: Optional[Any]=None


class ReadBlockedUsers(BaseModel):
    blocker_id: int
    blocked_id: int
    blocked_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class CallParticipants(BaseModel):
    call_id: int
    user_id: int
    joined_at_dt: Optional[Any]=None
    left_at_dt: Optional[Any]=None
    is_muted: int
    is_video_on: int


class ReadCallParticipants(BaseModel):
    call_id: int
    user_id: int
    joined_at_dt: Optional[Any]=None
    left_at_dt: Optional[Any]=None
    is_muted: int
    is_video_on: int
    class Config:
        from_attributes = True


class Calls(BaseModel):
    conversation_id: int
    initiated_by: int
    call_type: str
    status: str
    started_at_dt: Optional[Any]=None
    ended_at_dt: Optional[Any]=None
    duration_seconds: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadCalls(BaseModel):
    conversation_id: int
    initiated_by: int
    call_type: str
    status: str
    started_at_dt: Optional[Any]=None
    ended_at_dt: Optional[Any]=None
    duration_seconds: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ConversationMembers(BaseModel):
    conversation_id: int
    user_id: int
    role: str
    joined_at_dt: Optional[Any]=None
    muted_until_dt: Optional[Any]=None


class ReadConversationMembers(BaseModel):
    conversation_id: int
    user_id: int
    role: str
    joined_at_dt: Optional[Any]=None
    muted_until_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Conversations(BaseModel):
    type: str
    group_name: Optional[str]=None
    group_avatar_url: Optional[str]=None
    group_description: Optional[str]=None
    created_by: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadConversations(BaseModel):
    type: str
    group_name: Optional[str]=None
    group_avatar_url: Optional[str]=None
    group_description: Optional[str]=None
    created_by: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MessageReactions(BaseModel):
    message_id: int
    user_id: int
    emoji: str
    reacted_at_dt: Optional[Any]=None


class ReadMessageReactions(BaseModel):
    message_id: int
    user_id: int
    emoji: str
    reacted_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Messages(BaseModel):
    conversation_id: int
    sender_id: int
    content_type: str
    content: Optional[str]=None
    media_url: Optional[str]=None
    reply_to_message_id: Optional[Union[int, float]]=None
    status: str
    is_edited: int
    edited_at_dt: Optional[Any]=None
    deleted_at_dt: Optional[Any]=None
    sent_at_dt: Optional[Any]=None


class ReadMessages(BaseModel):
    conversation_id: int
    sender_id: int
    content_type: str
    content: Optional[str]=None
    media_url: Optional[str]=None
    reply_to_message_id: Optional[Union[int, float]]=None
    status: str
    is_edited: int
    edited_at_dt: Optional[Any]=None
    deleted_at_dt: Optional[Any]=None
    sent_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class NotificationSettings(BaseModel):
    user_id: int
    messages_enabled: int
    group_messages_enabled: int
    calls_enabled: int
    status_updates_enabled: int
    updated_at_dt: Optional[Any]=None


class ReadNotificationSettings(BaseModel):
    user_id: int
    messages_enabled: int
    group_messages_enabled: int
    calls_enabled: int
    status_updates_enabled: int
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class OtpVerifications(BaseModel):
    user_id: int
    otp_code: str
    purpose: str
    is_used: int
    expires_at_dt: Any
    created_at_dt: Optional[Any]=None


class ReadOtpVerifications(BaseModel):
    user_id: int
    otp_code: str
    purpose: str
    is_used: int
    expires_at_dt: Any
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    display_name: str
    avatar_url: Optional[str]=None
    about_bio: Optional[str]=None
    is_online: int
    last_seen_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    display_name: str
    avatar_url: Optional[str]=None
    about_bio: Optional[str]=None
    is_online: int
    last_seen_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StatusViews(BaseModel):
    status_id: int
    viewer_id: int
    viewed_at_dt: Optional[Any]=None


class ReadStatusViews(BaseModel):
    status_id: int
    viewer_id: int
    viewed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Statuses(BaseModel):
    user_id: int
    content_type: str
    content: Optional[str]=None
    background_color: Optional[str]=None
    expires_at_dt: Any
    created_at_dt: Optional[Any]=None


class ReadStatuses(BaseModel):
    user_id: int
    content_type: str
    content: Optional[str]=None
    background_color: Optional[str]=None
    expires_at_dt: Any
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserPrivacySettings(BaseModel):
    user_id: int
    last_seen_visibility: str
    profile_photo_visibility: str
    read_receipts_enabled: int
    online_status_visible: int
    updated_at_dt: Optional[Any]=None


class ReadUserPrivacySettings(BaseModel):
    user_id: int
    last_seen_visibility: str
    profile_photo_visibility: str
    read_receipts_enabled: int
    online_status_visible: int
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostBlockedUsers(BaseModel):
    blocker_id: Union[int, float] = Field(...)
    blocked_id: Union[int, float] = Field(...)
    blocked_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBlockedUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    blocker_id: Union[int, float] = Field(...)
    blocked_id: Union[int, float] = Field(...)
    blocked_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostConversationMembers(BaseModel):
    conversation_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    role: str = Field(..., max_length=20)
    joined_at_dt: Optional[str]=None
    muted_until_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutConversationMembersId(BaseModel):
    id: str = Field(..., max_length=100)
    conversation_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    role: str = Field(..., max_length=20)
    joined_at_dt: Optional[str]=None
    muted_until_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCallParticipants(BaseModel):
    call_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    joined_at_dt: Optional[str]=None
    left_at_dt: Optional[str]=None
    is_muted: Union[int, float] = Field(...)
    is_video_on: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PutCallParticipantsId(BaseModel):
    id: str = Field(..., max_length=100)
    call_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    joined_at_dt: Optional[str]=None
    left_at_dt: Optional[str]=None
    is_muted: Union[int, float] = Field(...)
    is_video_on: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostCalls(BaseModel):
    conversation_id: Union[int, float] = Field(...)
    initiated_by: Union[int, float] = Field(...)
    call_type: str = Field(..., max_length=10)
    status: str = Field(..., max_length=15)
    started_at_dt: Optional[str]=None
    ended_at_dt: Optional[str]=None
    duration_seconds: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCallsId(BaseModel):
    id: str = Field(..., max_length=100)
    conversation_id: Union[int, float] = Field(...)
    initiated_by: Union[int, float] = Field(...)
    call_type: str = Field(..., max_length=10)
    status: str = Field(..., max_length=15)
    started_at_dt: Optional[str]=None
    ended_at_dt: Optional[str]=None
    duration_seconds: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStatuses(BaseModel):
    user_id: Union[int, float] = Field(...)
    content_type: str = Field(..., max_length=10)
    content: Optional[str]=None
    background_color: Optional[str]=None
    expires_at_dt: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStatusesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    content_type: str = Field(..., max_length=10)
    content: Optional[str]=None
    background_color: Optional[str]=None
    expires_at_dt: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    display_name: str = Field(..., max_length=100)
    avatar_url: Optional[str]=None
    about_bio: Optional[str]=None
    is_online: Union[int, float] = Field(...)
    last_seen_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    display_name: str = Field(..., max_length=100)
    avatar_url: Optional[str]=None
    about_bio: Optional[str]=None
    is_online: Union[int, float] = Field(...)
    last_seen_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotificationSettings(BaseModel):
    user_id: Union[int, float] = Field(...)
    messages_enabled: Union[int, float] = Field(...)
    group_messages_enabled: Union[int, float] = Field(...)
    calls_enabled: Union[int, float] = Field(...)
    status_updates_enabled: Union[int, float] = Field(...)
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationSettingsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    messages_enabled: Union[int, float] = Field(...)
    group_messages_enabled: Union[int, float] = Field(...)
    calls_enabled: Union[int, float] = Field(...)
    status_updates_enabled: Union[int, float] = Field(...)
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMessages(BaseModel):
    conversation_id: Union[int, float] = Field(...)
    sender_id: Union[int, float] = Field(...)
    content_type: str = Field(..., max_length=20)
    content: Optional[str]=None
    media_url: Optional[str]=None
    reply_to_message_id: Optional[Union[int, float]]=None
    status: str = Field(..., max_length=15)
    is_edited: Union[int, float] = Field(...)
    edited_at_dt: Optional[str]=None
    deleted_at_dt: Optional[str]=None
    sent_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMessagesId(BaseModel):
    id: str = Field(..., max_length=100)
    conversation_id: Union[int, float] = Field(...)
    sender_id: Union[int, float] = Field(...)
    content_type: str = Field(..., max_length=20)
    content: Optional[str]=None
    media_url: Optional[str]=None
    reply_to_message_id: Optional[Union[int, float]]=None
    status: str = Field(..., max_length=15)
    is_edited: Union[int, float] = Field(...)
    edited_at_dt: Optional[str]=None
    deleted_at_dt: Optional[str]=None
    sent_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostConversations(BaseModel):
    type: str = Field(..., max_length=10)
    group_name: Optional[str]=None
    group_avatar_url: Optional[str]=None
    group_description: Optional[str]=None
    created_by: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutConversationsId(BaseModel):
    id: str = Field(..., max_length=100)
    type: str = Field(..., max_length=10)
    group_name: Optional[str]=None
    group_avatar_url: Optional[str]=None
    group_description: Optional[str]=None
    created_by: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserPrivacySettings(BaseModel):
    user_id: Union[int, float] = Field(...)
    last_seen_visibility: str = Field(..., max_length=20)
    profile_photo_visibility: str = Field(..., max_length=20)
    read_receipts_enabled: Union[int, float] = Field(...)
    online_status_visible: Union[int, float] = Field(...)
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserPrivacySettingsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    last_seen_visibility: str = Field(..., max_length=20)
    profile_photo_visibility: str = Field(..., max_length=20)
    read_receipts_enabled: Union[int, float] = Field(...)
    online_status_visible: Union[int, float] = Field(...)
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStatusViews(BaseModel):
    status_id: Union[int, float] = Field(...)
    viewer_id: Union[int, float] = Field(...)
    viewed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStatusViewsId(BaseModel):
    id: str = Field(..., max_length=100)
    status_id: Union[int, float] = Field(...)
    viewer_id: Union[int, float] = Field(...)
    viewed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostOtpVerifications(BaseModel):
    user_id: Union[int, float] = Field(...)
    otp_code: str = Field(..., max_length=10)
    purpose: str = Field(..., max_length=30)
    is_used: Union[int, float] = Field(...)
    expires_at_dt: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutOtpVerificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    otp_code: str = Field(..., max_length=10)
    purpose: str = Field(..., max_length=30)
    is_used: Union[int, float] = Field(...)
    expires_at_dt: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMessageReactions(BaseModel):
    message_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    emoji: str = Field(..., max_length=10)
    reacted_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMessageReactionsId(BaseModel):
    id: str = Field(..., max_length=100)
    message_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    emoji: str = Field(..., max_length=10)
    reacted_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetBlockedUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_blocked_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBlockedUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_blocked_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetConversationMembersIdQueryParams(BaseModel):
    """Query parameter validation for get_conversation_members_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteConversationMembersIdQueryParams(BaseModel):
    """Query parameter validation for delete_conversation_members_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCallParticipantsIdQueryParams(BaseModel):
    """Query parameter validation for get_call_participants_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCallParticipantsIdQueryParams(BaseModel):
    """Query parameter validation for delete_call_participants_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCallsIdQueryParams(BaseModel):
    """Query parameter validation for get_calls_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCallsIdQueryParams(BaseModel):
    """Query parameter validation for delete_calls_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStatusesIdQueryParams(BaseModel):
    """Query parameter validation for get_statuses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStatusesIdQueryParams(BaseModel):
    """Query parameter validation for delete_statuses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationSettingsIdQueryParams(BaseModel):
    """Query parameter validation for get_notification_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationSettingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notification_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMessagesIdQueryParams(BaseModel):
    """Query parameter validation for get_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMessagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetConversationsIdQueryParams(BaseModel):
    """Query parameter validation for get_conversations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteConversationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_conversations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserPrivacySettingsIdQueryParams(BaseModel):
    """Query parameter validation for get_user_privacy_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserPrivacySettingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_privacy_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStatusViewsIdQueryParams(BaseModel):
    """Query parameter validation for get_status_views_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStatusViewsIdQueryParams(BaseModel):
    """Query parameter validation for delete_status_views_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetOtpVerificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_otp_verifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteOtpVerificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_otp_verifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMessageReactionsIdQueryParams(BaseModel):
    """Query parameter validation for get_message_reactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMessageReactionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_message_reactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
