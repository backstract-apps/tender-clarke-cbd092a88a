from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_blocked_users(
    request: Request,
    db: Session,
):

    query = db.query(models.BlockedUsers)

    blocked_users_all = query.all()
    blocked_users_all = (
        [new_data.to_dict() for new_data in blocked_users_all]
        if blocked_users_all
        else blocked_users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"blocked_users_all": blocked_users_all},
    }
    return res


async def get_conversation_members(
    request: Request,
    db: Session,
):

    query = db.query(models.ConversationMembers)

    conversation_members_all = query.all()
    conversation_members_all = (
        [new_data.to_dict() for new_data in conversation_members_all]
        if conversation_members_all
        else conversation_members_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"conversation_members_all": conversation_members_all},
    }
    return res


async def get_call_participants(
    request: Request,
    db: Session,
):

    query = db.query(models.CallParticipants)

    call_participants_all = query.all()
    call_participants_all = (
        [new_data.to_dict() for new_data in call_participants_all]
        if call_participants_all
        else call_participants_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"call_participants_all": call_participants_all},
    }
    return res


async def get_calls(
    request: Request,
    db: Session,
):

    query = db.query(models.Calls)

    calls_all = query.all()
    calls_all = (
        [new_data.to_dict() for new_data in calls_all] if calls_all else calls_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"calls_all": calls_all},
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_messages(
    request: Request,
    db: Session,
):

    query = db.query(models.Messages)

    messages_all = query.all()
    messages_all = (
        [new_data.to_dict() for new_data in messages_all]
        if messages_all
        else messages_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_all": messages_all},
    }
    return res


async def get_user_privacy_settings(
    request: Request,
    db: Session,
):

    query = db.query(models.UserPrivacySettings)

    user_privacy_settings_all = query.all()
    user_privacy_settings_all = (
        [new_data.to_dict() for new_data in user_privacy_settings_all]
        if user_privacy_settings_all
        else user_privacy_settings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_privacy_settings_all": user_privacy_settings_all},
    }
    return res


async def get_conversations(
    request: Request,
    db: Session,
):

    query = db.query(models.Conversations)

    conversations_all = query.all()
    conversations_all = (
        [new_data.to_dict() for new_data in conversations_all]
        if conversations_all
        else conversations_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"conversations_all": conversations_all},
    }
    return res


async def get_message_reactions(
    request: Request,
    db: Session,
):

    query = db.query(models.MessageReactions)

    message_reactions_all = query.all()
    message_reactions_all = (
        [new_data.to_dict() for new_data in message_reactions_all]
        if message_reactions_all
        else message_reactions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"message_reactions_all": message_reactions_all},
    }
    return res


async def get_blocked_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BlockedUsers)
    query = query.filter(and_(models.BlockedUsers.id == id))

    blocked_users_one = query.first()

    blocked_users_one = (
        (
            blocked_users_one.to_dict()
            if hasattr(blocked_users_one, "to_dict")
            else vars(blocked_users_one)
        )
        if blocked_users_one
        else blocked_users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"blocked_users_one": blocked_users_one},
    }
    return res


async def post_blocked_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostBlockedUsers,
):
    blocker_id: Union[int, float] = raw_data.blocker_id
    blocked_id: Union[int, float] = raw_data.blocked_id
    blocked_at_dt: str = convert_to_datetime(raw_data.blocked_at_dt)

    record_to_be_added = {
        "blocked_id": blocked_id,
        "blocker_id": blocker_id,
        "blocked_at_dt": blocked_at_dt,
    }
    new_blocked_users = models.BlockedUsers(**record_to_be_added)
    db.add(new_blocked_users)
    db.commit()
    db.refresh(new_blocked_users)
    blocked_users_inserted_record = new_blocked_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"blocked_users_inserted_record": blocked_users_inserted_record},
    }
    return res


async def put_blocked_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBlockedUsersId,
):
    id: str = raw_data.id
    blocker_id: Union[int, float] = raw_data.blocker_id
    blocked_id: Union[int, float] = raw_data.blocked_id
    blocked_at_dt: str = convert_to_datetime(raw_data.blocked_at_dt)

    query = db.query(models.BlockedUsers)
    query = query.filter(and_(models.BlockedUsers.id == id))
    blocked_users_edited_record = query.first()

    if blocked_users_edited_record:
        for key, value in {
            "id": id,
            "blocked_id": blocked_id,
            "blocker_id": blocker_id,
            "blocked_at_dt": blocked_at_dt,
        }.items():
            setattr(blocked_users_edited_record, key, value)

        db.commit()

        db.refresh(blocked_users_edited_record)

        blocked_users_edited_record = (
            blocked_users_edited_record.to_dict()
            if hasattr(blocked_users_edited_record, "to_dict")
            else vars(blocked_users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"blocked_users_edited_record": blocked_users_edited_record},
    }
    return res


async def delete_blocked_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BlockedUsers)
    query = query.filter(and_(models.BlockedUsers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        blocked_users_deleted = record_to_delete.to_dict()
    else:
        blocked_users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"blocked_users_deleted": blocked_users_deleted},
    }
    return res


async def get_conversation_members_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ConversationMembers)
    query = query.filter(and_(models.ConversationMembers.id == id))

    conversation_members_one = query.first()

    conversation_members_one = (
        (
            conversation_members_one.to_dict()
            if hasattr(conversation_members_one, "to_dict")
            else vars(conversation_members_one)
        )
        if conversation_members_one
        else conversation_members_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"conversation_members_one": conversation_members_one},
    }
    return res


async def post_conversation_members(
    request: Request,
    db: Session,
    raw_data: schemas.PostConversationMembers,
):
    conversation_id: Union[int, float] = raw_data.conversation_id
    user_id: Union[int, float] = raw_data.user_id
    role: str = raw_data.role
    joined_at_dt: str = convert_to_datetime(raw_data.joined_at_dt)
    muted_until_dt: str = convert_to_datetime(raw_data.muted_until_dt)

    record_to_be_added = {
        "role": role,
        "user_id": user_id,
        "joined_at_dt": joined_at_dt,
        "muted_until_dt": muted_until_dt,
        "conversation_id": conversation_id,
    }
    new_conversation_members = models.ConversationMembers(**record_to_be_added)
    db.add(new_conversation_members)
    db.commit()
    db.refresh(new_conversation_members)
    conversation_members_inserted_record = new_conversation_members.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "conversation_members_inserted_record": conversation_members_inserted_record
        },
    }
    return res


async def put_conversation_members_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutConversationMembersId,
):
    id: str = raw_data.id
    conversation_id: Union[int, float] = raw_data.conversation_id
    user_id: Union[int, float] = raw_data.user_id
    role: str = raw_data.role
    joined_at_dt: str = convert_to_datetime(raw_data.joined_at_dt)
    muted_until_dt: str = convert_to_datetime(raw_data.muted_until_dt)

    query = db.query(models.ConversationMembers)
    query = query.filter(and_(models.ConversationMembers.id == id))
    conversation_members_edited_record = query.first()

    if conversation_members_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "user_id": user_id,
            "joined_at_dt": joined_at_dt,
            "muted_until_dt": muted_until_dt,
            "conversation_id": conversation_id,
        }.items():
            setattr(conversation_members_edited_record, key, value)

        db.commit()

        db.refresh(conversation_members_edited_record)

        conversation_members_edited_record = (
            conversation_members_edited_record.to_dict()
            if hasattr(conversation_members_edited_record, "to_dict")
            else vars(conversation_members_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "conversation_members_edited_record": conversation_members_edited_record
        },
    }
    return res


async def delete_conversation_members_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ConversationMembers)
    query = query.filter(and_(models.ConversationMembers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        conversation_members_deleted = record_to_delete.to_dict()
    else:
        conversation_members_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"conversation_members_deleted": conversation_members_deleted},
    }
    return res


async def get_status_views(
    request: Request,
    db: Session,
):

    query = db.query(models.StatusViews)

    status_views_all = query.all()
    status_views_all = (
        [new_data.to_dict() for new_data in status_views_all]
        if status_views_all
        else status_views_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"status_views_all": status_views_all},
    }
    return res


async def get_call_participants_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CallParticipants)
    query = query.filter(and_(models.CallParticipants.id == id))

    call_participants_one = query.first()

    call_participants_one = (
        (
            call_participants_one.to_dict()
            if hasattr(call_participants_one, "to_dict")
            else vars(call_participants_one)
        )
        if call_participants_one
        else call_participants_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"call_participants_one": call_participants_one},
    }
    return res


async def post_call_participants(
    request: Request,
    db: Session,
    raw_data: schemas.PostCallParticipants,
):
    call_id: Union[int, float] = raw_data.call_id
    user_id: Union[int, float] = raw_data.user_id
    joined_at_dt: str = convert_to_datetime(raw_data.joined_at_dt)
    left_at_dt: str = convert_to_datetime(raw_data.left_at_dt)
    is_muted: Union[int, float] = raw_data.is_muted
    is_video_on: Union[int, float] = raw_data.is_video_on

    record_to_be_added = {
        "call_id": call_id,
        "user_id": user_id,
        "is_muted": is_muted,
        "left_at_dt": left_at_dt,
        "is_video_on": is_video_on,
        "joined_at_dt": joined_at_dt,
    }
    new_call_participants = models.CallParticipants(**record_to_be_added)
    db.add(new_call_participants)
    db.commit()
    db.refresh(new_call_participants)
    call_participants_inserted_record = new_call_participants.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "call_participants_inserted_record": call_participants_inserted_record
        },
    }
    return res


async def put_call_participants_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCallParticipantsId,
):
    id: str = raw_data.id
    call_id: Union[int, float] = raw_data.call_id
    user_id: Union[int, float] = raw_data.user_id
    joined_at_dt: str = convert_to_datetime(raw_data.joined_at_dt)
    left_at_dt: str = convert_to_datetime(raw_data.left_at_dt)
    is_muted: Union[int, float] = raw_data.is_muted
    is_video_on: Union[int, float] = raw_data.is_video_on

    query = db.query(models.CallParticipants)
    query = query.filter(and_(models.CallParticipants.id == id))
    call_participants_edited_record = query.first()

    if call_participants_edited_record:
        for key, value in {
            "id": id,
            "call_id": call_id,
            "user_id": user_id,
            "is_muted": is_muted,
            "left_at_dt": left_at_dt,
            "is_video_on": is_video_on,
            "joined_at_dt": joined_at_dt,
        }.items():
            setattr(call_participants_edited_record, key, value)

        db.commit()

        db.refresh(call_participants_edited_record)

        call_participants_edited_record = (
            call_participants_edited_record.to_dict()
            if hasattr(call_participants_edited_record, "to_dict")
            else vars(call_participants_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"call_participants_edited_record": call_participants_edited_record},
    }
    return res


async def delete_call_participants_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CallParticipants)
    query = query.filter(and_(models.CallParticipants.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        call_participants_deleted = record_to_delete.to_dict()
    else:
        call_participants_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"call_participants_deleted": call_participants_deleted},
    }
    return res


async def get_notification_settings(
    request: Request,
    db: Session,
):

    query = db.query(models.NotificationSettings)

    notification_settings_all = query.all()
    notification_settings_all = (
        [new_data.to_dict() for new_data in notification_settings_all]
        if notification_settings_all
        else notification_settings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_settings_all": notification_settings_all},
    }
    return res


async def get_calls_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Calls)
    query = query.filter(and_(models.Calls.id == id))

    calls_one = query.first()

    calls_one = (
        (calls_one.to_dict() if hasattr(calls_one, "to_dict") else vars(calls_one))
        if calls_one
        else calls_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"calls_one": calls_one},
    }
    return res


async def post_calls(
    request: Request,
    db: Session,
    raw_data: schemas.PostCalls,
):
    conversation_id: Union[int, float] = raw_data.conversation_id
    initiated_by: Union[int, float] = raw_data.initiated_by
    call_type: str = raw_data.call_type
    status: str = raw_data.status
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    ended_at_dt: str = convert_to_datetime(raw_data.ended_at_dt)
    duration_seconds: Union[int, float] = raw_data.duration_seconds
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "call_type": call_type,
        "ended_at_dt": ended_at_dt,
        "initiated_by": initiated_by,
        "created_at_dt": created_at_dt,
        "started_at_dt": started_at_dt,
        "conversation_id": conversation_id,
        "duration_seconds": duration_seconds,
    }
    new_calls = models.Calls(**record_to_be_added)
    db.add(new_calls)
    db.commit()
    db.refresh(new_calls)
    calls_inserted_record = new_calls.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"calls_inserted_record": calls_inserted_record},
    }
    return res


async def put_calls_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCallsId,
):
    id: str = raw_data.id
    conversation_id: Union[int, float] = raw_data.conversation_id
    initiated_by: Union[int, float] = raw_data.initiated_by
    call_type: str = raw_data.call_type
    status: str = raw_data.status
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    ended_at_dt: str = convert_to_datetime(raw_data.ended_at_dt)
    duration_seconds: Union[int, float] = raw_data.duration_seconds
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Calls)
    query = query.filter(and_(models.Calls.id == id))
    calls_edited_record = query.first()

    if calls_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "call_type": call_type,
            "ended_at_dt": ended_at_dt,
            "initiated_by": initiated_by,
            "created_at_dt": created_at_dt,
            "started_at_dt": started_at_dt,
            "conversation_id": conversation_id,
            "duration_seconds": duration_seconds,
        }.items():
            setattr(calls_edited_record, key, value)

        db.commit()

        db.refresh(calls_edited_record)

        calls_edited_record = (
            calls_edited_record.to_dict()
            if hasattr(calls_edited_record, "to_dict")
            else vars(calls_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"calls_edited_record": calls_edited_record},
    }
    return res


async def delete_calls_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Calls)
    query = query.filter(and_(models.Calls.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        calls_deleted = record_to_delete.to_dict()
    else:
        calls_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"calls_deleted": calls_deleted},
    }
    return res


async def get_statuses(
    request: Request,
    db: Session,
):

    query = db.query(models.Statuses)

    statuses_all = query.all()
    statuses_all = (
        [new_data.to_dict() for new_data in statuses_all]
        if statuses_all
        else statuses_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"statuses_all": statuses_all},
    }
    return res


async def get_statuses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Statuses)
    query = query.filter(and_(models.Statuses.id == id))

    statuses_one = query.first()

    statuses_one = (
        (
            statuses_one.to_dict()
            if hasattr(statuses_one, "to_dict")
            else vars(statuses_one)
        )
        if statuses_one
        else statuses_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"statuses_one": statuses_one},
    }
    return res


async def post_statuses(
    request: Request,
    db: Session,
    raw_data: schemas.PostStatuses,
):
    user_id: Union[int, float] = raw_data.user_id
    content_type: str = raw_data.content_type
    content: str = raw_data.content
    background_color: str = raw_data.background_color
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "content": content,
        "user_id": user_id,
        "content_type": content_type,
        "created_at_dt": created_at_dt,
        "expires_at_dt": expires_at_dt,
        "background_color": background_color,
    }
    new_statuses = models.Statuses(**record_to_be_added)
    db.add(new_statuses)
    db.commit()
    db.refresh(new_statuses)
    statuses_inserted_record = new_statuses.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"statuses_inserted_record": statuses_inserted_record},
    }
    return res


async def put_statuses_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStatusesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    content_type: str = raw_data.content_type
    content: str = raw_data.content
    background_color: str = raw_data.background_color
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Statuses)
    query = query.filter(and_(models.Statuses.id == id))
    statuses_edited_record = query.first()

    if statuses_edited_record:
        for key, value in {
            "id": id,
            "content": content,
            "user_id": user_id,
            "content_type": content_type,
            "created_at_dt": created_at_dt,
            "expires_at_dt": expires_at_dt,
            "background_color": background_color,
        }.items():
            setattr(statuses_edited_record, key, value)

        db.commit()

        db.refresh(statuses_edited_record)

        statuses_edited_record = (
            statuses_edited_record.to_dict()
            if hasattr(statuses_edited_record, "to_dict")
            else vars(statuses_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"statuses_edited_record": statuses_edited_record},
    }
    return res


async def delete_statuses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Statuses)
    query = query.filter(and_(models.Statuses.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        statuses_deleted = record_to_delete.to_dict()
    else:
        statuses_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"statuses_deleted": statuses_deleted},
    }
    return res


async def get_otp_verifications(
    request: Request,
    db: Session,
):

    query = db.query(models.OtpVerifications)

    otp_verifications_all = query.all()
    otp_verifications_all = (
        [new_data.to_dict() for new_data in otp_verifications_all]
        if otp_verifications_all
        else otp_verifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"otp_verifications_all": otp_verifications_all},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    avatar_url: str = raw_data.avatar_url
    about_bio: str = raw_data.about_bio
    is_online: Union[int, float] = raw_data.is_online
    last_seen_at_dt: str = convert_to_datetime(raw_data.last_seen_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "about_bio": about_bio,
        "is_online": is_online,
        "avatar_url": avatar_url,
        "display_name": display_name,
        "updated_at_dt": updated_at_dt,
        "last_seen_at_dt": last_seen_at_dt,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    avatar_url: str = raw_data.avatar_url
    about_bio: str = raw_data.about_bio
    is_online: Union[int, float] = raw_data.is_online
    last_seen_at_dt: str = convert_to_datetime(raw_data.last_seen_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "about_bio": about_bio,
            "is_online": is_online,
            "avatar_url": avatar_url,
            "display_name": display_name,
            "updated_at_dt": updated_at_dt,
            "last_seen_at_dt": last_seen_at_dt,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def get_notification_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NotificationSettings)
    query = query.filter(and_(models.NotificationSettings.id == id))

    notification_settings_one = query.first()

    notification_settings_one = (
        (
            notification_settings_one.to_dict()
            if hasattr(notification_settings_one, "to_dict")
            else vars(notification_settings_one)
        )
        if notification_settings_one
        else notification_settings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_settings_one": notification_settings_one},
    }
    return res


async def post_notification_settings(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotificationSettings,
):
    user_id: Union[int, float] = raw_data.user_id
    messages_enabled: Union[int, float] = raw_data.messages_enabled
    group_messages_enabled: Union[int, float] = raw_data.group_messages_enabled
    calls_enabled: Union[int, float] = raw_data.calls_enabled
    status_updates_enabled: Union[int, float] = raw_data.status_updates_enabled
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "calls_enabled": calls_enabled,
        "updated_at_dt": updated_at_dt,
        "messages_enabled": messages_enabled,
        "group_messages_enabled": group_messages_enabled,
        "status_updates_enabled": status_updates_enabled,
    }
    new_notification_settings = models.NotificationSettings(**record_to_be_added)
    db.add(new_notification_settings)
    db.commit()
    db.refresh(new_notification_settings)
    notification_settings_inserted_record = new_notification_settings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "notification_settings_inserted_record": notification_settings_inserted_record
        },
    }
    return res


async def put_notification_settings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationSettingsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    messages_enabled: Union[int, float] = raw_data.messages_enabled
    group_messages_enabled: Union[int, float] = raw_data.group_messages_enabled
    calls_enabled: Union[int, float] = raw_data.calls_enabled
    status_updates_enabled: Union[int, float] = raw_data.status_updates_enabled
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.NotificationSettings)
    query = query.filter(and_(models.NotificationSettings.id == id))
    notification_settings_edited_record = query.first()

    if notification_settings_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "calls_enabled": calls_enabled,
            "updated_at_dt": updated_at_dt,
            "messages_enabled": messages_enabled,
            "group_messages_enabled": group_messages_enabled,
            "status_updates_enabled": status_updates_enabled,
        }.items():
            setattr(notification_settings_edited_record, key, value)

        db.commit()

        db.refresh(notification_settings_edited_record)

        notification_settings_edited_record = (
            notification_settings_edited_record.to_dict()
            if hasattr(notification_settings_edited_record, "to_dict")
            else vars(notification_settings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "notification_settings_edited_record": notification_settings_edited_record
        },
    }
    return res


async def delete_notification_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NotificationSettings)
    query = query.filter(and_(models.NotificationSettings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notification_settings_deleted = record_to_delete.to_dict()
    else:
        notification_settings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notification_settings_deleted": notification_settings_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzcnRyYW5sYXRvcnBydG5AZ21haWwuY29tIiwgInVzZXJfaWQiOiAiZGZmN2VlNzExZjJhNDA2Njg4NTgxNmJiZjBkMDYzNDQiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiU3IgVHJhbnNsYXRvclBSVE4iLCAic2lnbnVwX3F1ZXN0aW9uIjogMCwgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODA2NDk4NzYsICJleHBpcnlfdGltZSI6IDE3ODA2NDk4NzZ9ZZRCbXXhkJ51plruhDv6JpQ0pH4ANlZnm1DCxc0ZCiDXj9L-YxWfO_3t9ZcEWLUBMrlkoDr7BnvzmUEFk-6BDQ",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_a8dc73ff585b4dbf8c8d5504bfa39038",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Messages)
    query = query.filter(and_(models.Messages.id == id))

    messages_one = query.first()

    messages_one = (
        (
            messages_one.to_dict()
            if hasattr(messages_one, "to_dict")
            else vars(messages_one)
        )
        if messages_one
        else messages_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_one": messages_one},
    }
    return res


async def post_messages(
    request: Request,
    db: Session,
    raw_data: schemas.PostMessages,
):
    conversation_id: Union[int, float] = raw_data.conversation_id
    sender_id: Union[int, float] = raw_data.sender_id
    content_type: str = raw_data.content_type
    content: str = raw_data.content
    media_url: str = raw_data.media_url
    reply_to_message_id: Union[int, float] = raw_data.reply_to_message_id
    status: str = raw_data.status
    is_edited: Union[int, float] = raw_data.is_edited
    edited_at_dt: str = convert_to_datetime(raw_data.edited_at_dt)
    deleted_at_dt: str = convert_to_datetime(raw_data.deleted_at_dt)
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)

    record_to_be_added = {
        "status": status,
        "content": content,
        "is_edited": is_edited,
        "media_url": media_url,
        "sender_id": sender_id,
        "sent_at_dt": sent_at_dt,
        "content_type": content_type,
        "edited_at_dt": edited_at_dt,
        "deleted_at_dt": deleted_at_dt,
        "conversation_id": conversation_id,
        "reply_to_message_id": reply_to_message_id,
    }
    new_messages = models.Messages(**record_to_be_added)
    db.add(new_messages)
    db.commit()
    db.refresh(new_messages)
    messages_inserted_record = new_messages.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_inserted_record": messages_inserted_record},
    }
    return res


async def put_messages_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMessagesId,
):
    id: str = raw_data.id
    conversation_id: Union[int, float] = raw_data.conversation_id
    sender_id: Union[int, float] = raw_data.sender_id
    content_type: str = raw_data.content_type
    content: str = raw_data.content
    media_url: str = raw_data.media_url
    reply_to_message_id: Union[int, float] = raw_data.reply_to_message_id
    status: str = raw_data.status
    is_edited: Union[int, float] = raw_data.is_edited
    edited_at_dt: str = convert_to_datetime(raw_data.edited_at_dt)
    deleted_at_dt: str = convert_to_datetime(raw_data.deleted_at_dt)
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)

    query = db.query(models.Messages)
    query = query.filter(and_(models.Messages.id == id))
    messages_edited_record = query.first()

    if messages_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "content": content,
            "is_edited": is_edited,
            "media_url": media_url,
            "sender_id": sender_id,
            "sent_at_dt": sent_at_dt,
            "content_type": content_type,
            "edited_at_dt": edited_at_dt,
            "deleted_at_dt": deleted_at_dt,
            "conversation_id": conversation_id,
            "reply_to_message_id": reply_to_message_id,
        }.items():
            setattr(messages_edited_record, key, value)

        db.commit()

        db.refresh(messages_edited_record)

        messages_edited_record = (
            messages_edited_record.to_dict()
            if hasattr(messages_edited_record, "to_dict")
            else vars(messages_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_edited_record": messages_edited_record},
    }
    return res


async def delete_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Messages)
    query = query.filter(and_(models.Messages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        messages_deleted = record_to_delete.to_dict()
    else:
        messages_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_deleted": messages_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """etnshkCJuh7jOsEw8ju97hgZt2a3_h4H3tiQy-mypZk="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_conversations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Conversations)
    query = query.filter(and_(models.Conversations.id == id))

    conversations_one = query.first()

    conversations_one = (
        (
            conversations_one.to_dict()
            if hasattr(conversations_one, "to_dict")
            else vars(conversations_one)
        )
        if conversations_one
        else conversations_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"conversations_one": conversations_one},
    }
    return res


async def post_conversations(
    request: Request,
    db: Session,
    raw_data: schemas.PostConversations,
):
    type: str = raw_data.type
    group_name: str = raw_data.group_name
    group_avatar_url: str = raw_data.group_avatar_url
    group_description: str = raw_data.group_description
    created_by: Union[int, float] = raw_data.created_by
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "type": type,
        "created_by": created_by,
        "group_name": group_name,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "group_avatar_url": group_avatar_url,
        "group_description": group_description,
    }
    new_conversations = models.Conversations(**record_to_be_added)
    db.add(new_conversations)
    db.commit()
    db.refresh(new_conversations)
    conversations_inserted_record = new_conversations.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"conversations_inserted_record": conversations_inserted_record},
    }
    return res


async def put_conversations_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutConversationsId,
):
    id: str = raw_data.id
    type: str = raw_data.type
    group_name: str = raw_data.group_name
    group_avatar_url: str = raw_data.group_avatar_url
    group_description: str = raw_data.group_description
    created_by: Union[int, float] = raw_data.created_by
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Conversations)
    query = query.filter(and_(models.Conversations.id == id))
    conversations_edited_record = query.first()

    if conversations_edited_record:
        for key, value in {
            "id": id,
            "type": type,
            "created_by": created_by,
            "group_name": group_name,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "group_avatar_url": group_avatar_url,
            "group_description": group_description,
        }.items():
            setattr(conversations_edited_record, key, value)

        db.commit()

        db.refresh(conversations_edited_record)

        conversations_edited_record = (
            conversations_edited_record.to_dict()
            if hasattr(conversations_edited_record, "to_dict")
            else vars(conversations_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"conversations_edited_record": conversations_edited_record},
    }
    return res


async def delete_conversations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Conversations)
    query = query.filter(and_(models.Conversations.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        conversations_deleted = record_to_delete.to_dict()
    else:
        conversations_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"conversations_deleted": conversations_deleted},
    }
    return res


async def get_user_privacy_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserPrivacySettings)
    query = query.filter(and_(models.UserPrivacySettings.id == id))

    user_privacy_settings_one = query.first()

    user_privacy_settings_one = (
        (
            user_privacy_settings_one.to_dict()
            if hasattr(user_privacy_settings_one, "to_dict")
            else vars(user_privacy_settings_one)
        )
        if user_privacy_settings_one
        else user_privacy_settings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_privacy_settings_one": user_privacy_settings_one},
    }
    return res


async def post_user_privacy_settings(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserPrivacySettings,
):
    user_id: Union[int, float] = raw_data.user_id
    last_seen_visibility: str = raw_data.last_seen_visibility
    profile_photo_visibility: str = raw_data.profile_photo_visibility
    read_receipts_enabled: Union[int, float] = raw_data.read_receipts_enabled
    online_status_visible: Union[int, float] = raw_data.online_status_visible
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "updated_at_dt": updated_at_dt,
        "last_seen_visibility": last_seen_visibility,
        "online_status_visible": online_status_visible,
        "read_receipts_enabled": read_receipts_enabled,
        "profile_photo_visibility": profile_photo_visibility,
    }
    new_user_privacy_settings = models.UserPrivacySettings(**record_to_be_added)
    db.add(new_user_privacy_settings)
    db.commit()
    db.refresh(new_user_privacy_settings)
    user_privacy_settings_inserted_record = new_user_privacy_settings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_privacy_settings_inserted_record": user_privacy_settings_inserted_record
        },
    }
    return res


async def put_user_privacy_settings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserPrivacySettingsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    last_seen_visibility: str = raw_data.last_seen_visibility
    profile_photo_visibility: str = raw_data.profile_photo_visibility
    read_receipts_enabled: Union[int, float] = raw_data.read_receipts_enabled
    online_status_visible: Union[int, float] = raw_data.online_status_visible
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserPrivacySettings)
    query = query.filter(and_(models.UserPrivacySettings.id == id))
    user_privacy_settings_edited_record = query.first()

    if user_privacy_settings_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "updated_at_dt": updated_at_dt,
            "last_seen_visibility": last_seen_visibility,
            "online_status_visible": online_status_visible,
            "read_receipts_enabled": read_receipts_enabled,
            "profile_photo_visibility": profile_photo_visibility,
        }.items():
            setattr(user_privacy_settings_edited_record, key, value)

        db.commit()

        db.refresh(user_privacy_settings_edited_record)

        user_privacy_settings_edited_record = (
            user_privacy_settings_edited_record.to_dict()
            if hasattr(user_privacy_settings_edited_record, "to_dict")
            else vars(user_privacy_settings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_privacy_settings_edited_record": user_privacy_settings_edited_record
        },
    }
    return res


async def delete_user_privacy_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserPrivacySettings)
    query = query.filter(and_(models.UserPrivacySettings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_privacy_settings_deleted = record_to_delete.to_dict()
    else:
        user_privacy_settings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_privacy_settings_deleted": user_privacy_settings_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """etnshkCJuh7jOsEw8ju97hgZt2a3_h4H3tiQy-mypZk="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_status_views_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StatusViews)
    query = query.filter(and_(models.StatusViews.id == id))

    status_views_one = query.first()

    status_views_one = (
        (
            status_views_one.to_dict()
            if hasattr(status_views_one, "to_dict")
            else vars(status_views_one)
        )
        if status_views_one
        else status_views_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"status_views_one": status_views_one},
    }
    return res


async def post_status_views(
    request: Request,
    db: Session,
    raw_data: schemas.PostStatusViews,
):
    status_id: Union[int, float] = raw_data.status_id
    viewer_id: Union[int, float] = raw_data.viewer_id
    viewed_at_dt: str = convert_to_datetime(raw_data.viewed_at_dt)

    record_to_be_added = {
        "status_id": status_id,
        "viewer_id": viewer_id,
        "viewed_at_dt": viewed_at_dt,
    }
    new_status_views = models.StatusViews(**record_to_be_added)
    db.add(new_status_views)
    db.commit()
    db.refresh(new_status_views)
    status_views_inserted_record = new_status_views.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"status_views_inserted_record": status_views_inserted_record},
    }
    return res


async def put_status_views_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStatusViewsId,
):
    id: str = raw_data.id
    status_id: Union[int, float] = raw_data.status_id
    viewer_id: Union[int, float] = raw_data.viewer_id
    viewed_at_dt: str = convert_to_datetime(raw_data.viewed_at_dt)

    query = db.query(models.StatusViews)
    query = query.filter(and_(models.StatusViews.id == id))
    status_views_edited_record = query.first()

    if status_views_edited_record:
        for key, value in {
            "id": id,
            "status_id": status_id,
            "viewer_id": viewer_id,
            "viewed_at_dt": viewed_at_dt,
        }.items():
            setattr(status_views_edited_record, key, value)

        db.commit()

        db.refresh(status_views_edited_record)

        status_views_edited_record = (
            status_views_edited_record.to_dict()
            if hasattr(status_views_edited_record, "to_dict")
            else vars(status_views_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"status_views_edited_record": status_views_edited_record},
    }
    return res


async def delete_status_views_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StatusViews)
    query = query.filter(and_(models.StatusViews.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        status_views_deleted = record_to_delete.to_dict()
    else:
        status_views_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"status_views_deleted": status_views_deleted},
    }
    return res


async def get_otp_verifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OtpVerifications)
    query = query.filter(and_(models.OtpVerifications.id == id))

    otp_verifications_one = query.first()

    otp_verifications_one = (
        (
            otp_verifications_one.to_dict()
            if hasattr(otp_verifications_one, "to_dict")
            else vars(otp_verifications_one)
        )
        if otp_verifications_one
        else otp_verifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"otp_verifications_one": otp_verifications_one},
    }
    return res


async def post_otp_verifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostOtpVerifications,
):
    user_id: Union[int, float] = raw_data.user_id
    otp_code: str = raw_data.otp_code
    purpose: str = raw_data.purpose
    is_used: Union[int, float] = raw_data.is_used
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "is_used": is_used,
        "purpose": purpose,
        "user_id": user_id,
        "otp_code": otp_code,
        "created_at_dt": created_at_dt,
        "expires_at_dt": expires_at_dt,
    }
    new_otp_verifications = models.OtpVerifications(**record_to_be_added)
    db.add(new_otp_verifications)
    db.commit()
    db.refresh(new_otp_verifications)
    otp_verifications_inserted_record = new_otp_verifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "otp_verifications_inserted_record": otp_verifications_inserted_record
        },
    }
    return res


async def put_otp_verifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutOtpVerificationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    otp_code: str = raw_data.otp_code
    purpose: str = raw_data.purpose
    is_used: Union[int, float] = raw_data.is_used
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.OtpVerifications)
    query = query.filter(and_(models.OtpVerifications.id == id))
    otp_verifications_edited_record = query.first()

    if otp_verifications_edited_record:
        for key, value in {
            "id": id,
            "is_used": is_used,
            "purpose": purpose,
            "user_id": user_id,
            "otp_code": otp_code,
            "created_at_dt": created_at_dt,
            "expires_at_dt": expires_at_dt,
        }.items():
            setattr(otp_verifications_edited_record, key, value)

        db.commit()

        db.refresh(otp_verifications_edited_record)

        otp_verifications_edited_record = (
            otp_verifications_edited_record.to_dict()
            if hasattr(otp_verifications_edited_record, "to_dict")
            else vars(otp_verifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"otp_verifications_edited_record": otp_verifications_edited_record},
    }
    return res


async def delete_otp_verifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.OtpVerifications)
    query = query.filter(and_(models.OtpVerifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        otp_verifications_deleted = record_to_delete.to_dict()
    else:
        otp_verifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"otp_verifications_deleted": otp_verifications_deleted},
    }
    return res


async def get_message_reactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MessageReactions)
    query = query.filter(and_(models.MessageReactions.id == id))

    message_reactions_one = query.first()

    message_reactions_one = (
        (
            message_reactions_one.to_dict()
            if hasattr(message_reactions_one, "to_dict")
            else vars(message_reactions_one)
        )
        if message_reactions_one
        else message_reactions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"message_reactions_one": message_reactions_one},
    }
    return res


async def post_message_reactions(
    request: Request,
    db: Session,
    raw_data: schemas.PostMessageReactions,
):
    message_id: Union[int, float] = raw_data.message_id
    user_id: Union[int, float] = raw_data.user_id
    emoji: str = raw_data.emoji
    reacted_at_dt: str = convert_to_datetime(raw_data.reacted_at_dt)

    record_to_be_added = {
        "emoji": emoji,
        "user_id": user_id,
        "message_id": message_id,
        "reacted_at_dt": reacted_at_dt,
    }
    new_message_reactions = models.MessageReactions(**record_to_be_added)
    db.add(new_message_reactions)
    db.commit()
    db.refresh(new_message_reactions)
    message_reactions_inserted_record = new_message_reactions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "message_reactions_inserted_record": message_reactions_inserted_record
        },
    }
    return res


async def put_message_reactions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMessageReactionsId,
):
    id: str = raw_data.id
    message_id: Union[int, float] = raw_data.message_id
    user_id: Union[int, float] = raw_data.user_id
    emoji: str = raw_data.emoji
    reacted_at_dt: str = convert_to_datetime(raw_data.reacted_at_dt)

    query = db.query(models.MessageReactions)
    query = query.filter(and_(models.MessageReactions.id == id))
    message_reactions_edited_record = query.first()

    if message_reactions_edited_record:
        for key, value in {
            "id": id,
            "emoji": emoji,
            "user_id": user_id,
            "message_id": message_id,
            "reacted_at_dt": reacted_at_dt,
        }.items():
            setattr(message_reactions_edited_record, key, value)

        db.commit()

        db.refresh(message_reactions_edited_record)

        message_reactions_edited_record = (
            message_reactions_edited_record.to_dict()
            if hasattr(message_reactions_edited_record, "to_dict")
            else vars(message_reactions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"message_reactions_edited_record": message_reactions_edited_record},
    }
    return res


async def delete_message_reactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MessageReactions)
    query = query.filter(and_(models.MessageReactions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        message_reactions_deleted = record_to_delete.to_dict()
    else:
        message_reactions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"message_reactions_deleted": message_reactions_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """etnshkCJuh7jOsEw8ju97hgZt2a3_h4H3tiQy-mypZk=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
