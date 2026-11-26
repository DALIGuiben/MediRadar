from uuid import UUID
from fastapi import APIRouter, HTTPException
from sqlalchemy import select
from app.core.security import Session, CurrentUser
from app.models.platform import Notification
from app.schemas.platform import NotificationResponse, ReadNotification
from app.services.portal_service import notifications

router = APIRouter(prefix="/api/v1/notifications", tags=["notifications"])

@router.get("", response_model=list[NotificationResponse])
async def list_notifications(session: Session, user: CurrentUser):
    return await notifications(session, user.id)

@router.patch("/{notification_id}", response_model=NotificationResponse)
async def mark_read(notification_id: UUID, data: ReadNotification, session: Session, user: CurrentUser):
    row = await session.scalar(select(Notification).where(Notification.id == notification_id, Notification.user_id == user.id).with_for_update())
    if not row:
        raise HTTPException(404, "Notification introuvable.")
    row.is_read = data.is_read
    await session.commit()
    return NotificationResponse(id=row.id, kind=row.kind, title=row.title, message=row.message, is_read=row.is_read, created_at=row.created_at)
