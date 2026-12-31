
import os
import json

from fastapi import APIRouter, Request, HTTPException, Depends
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from svix.webhooks import Webhook, WebhookVerificationError

import models
from database import get_db


router = APIRouter(
    prefix="/webhooks",
    tags=["Webhooks"]
)


@router.post("/resend")
async def resend_webhook(
    request: Request,
    db: Session = Depends(get_db)
):
    payload = await request.body()

    secret = os.getenv("RESEND_WEBHOOK_SECRET")

    if not secret:
        raise HTTPException(
            status_code=500,
            detail="Webhook secret not configured"
        )

    headers = {
        "svix-id": request.headers.get("svix-id"),
        "svix-timestamp": request.headers.get("svix-timestamp"),
        "svix-signature": request.headers.get("svix-signature")
    }

    try:
        wh = Webhook(secret)
        wh.verify(payload, headers)
        event = json.loads(payload)

    except WebhookVerificationError:
        raise HTTPException(
            status_code=400,
            detail="Invalid webhook signature"
        )

    except (json.JSONDecodeError, UnicodeDecodeError):
        raise HTTPException(
            status_code=400,
            detail="Invalid webhook JSON"
        )

    if not isinstance(event, dict):
        raise HTTPException(
            status_code=400,
            detail="Invalid webhook payload"
        )

    webhook_id = headers["svix-id"]

    if not webhook_id:
        raise HTTPException(
            status_code=400,
            detail="Missing webhook ID"
        )

    data = event.get("data", {})

    if not isinstance(data, dict):
        raise HTTPException(
            status_code=400,
            detail="Invalid webhook data"
        )

    existing_event = db.query(models.EmailWebhookEvent).filter(
        models.EmailWebhookEvent.webhook_id == webhook_id
    ).first()

    if existing_event:
        return {
            "message": "Webhook event already processed"
        }

    event_type = event.get("type")

    if not event_type:
        raise HTTPException(
            status_code=400,
            detail="Missing webhook event type"
        )

    email_event = models.EmailWebhookEvent(
        webhook_id=webhook_id,
        event_type=event_type,
        email_id=data.get("email_id"),
        payload=event
    )

    try:
        db.add(email_event)
        db.commit()

    except IntegrityError:
        db.rollback()

        existing_event = db.query(models.EmailWebhookEvent).filter(
            models.EmailWebhookEvent.webhook_id == webhook_id
        ).first()

        if existing_event:
            return {
                "message": "Webhook event already processed"
            }

        raise HTTPException(
            status_code=500,
            detail="Database integrity error"
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not save webhook event"
        )

    return {
        "message": "Webhook received successfully"
    }
