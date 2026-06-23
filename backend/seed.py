"""Seed script — creates demo data for local development."""
import uuid
from datetime import datetime, timezone, timedelta

from app.db.session import SessionLocal
from app.db.models.business import Business
from app.db.models.user import User
from app.db.models.lead import Lead
from app.db.models.call import Call
from app.db.models.message import Message
from app.core.security import hash_password


def seed():
    db = SessionLocal()
    try:
        # Idempotent: skip if data already exists
        if db.query(Business).first():
            print("Seed data already present, skipping.")
            return

        business = Business(
            id=uuid.uuid4(),
            name="Apex Roofing Co.",
            slug="apex-roofing",
            niche="roofing",
            owner_name="John Apex",
            owner_phone="+15555550100",
            owner_email="john@apexroofing.example.com",
            twilio_phone="+15555550199",
            service_area="Chicago metro, Oak Park, Evanston",
            intake_prompt="Ask about the type of damage, urgency, and job address.",
            missed_call_sms_template=(
                "Hi! Sorry we missed your call to Apex Roofing. "
                "What do you need help with, and what's the address or ZIP for the job?"
            ),
            followup_enabled=True,
        )
        db.add(business)
        db.flush()

        user = User(
            id=uuid.uuid4(),
            business_id=business.id,
            email="john@apexroofing.example.com",
            password_hash=hash_password("password123"),
            full_name="John Apex",
            role="owner",
        )
        db.add(user)
        db.flush()

        lead = Lead(
            id=uuid.uuid4(),
            business_id=business.id,
            primary_phone="+15555550200",
            name="Jane Caller",
            source="phone_call",
            status="qualified",
            service_type="roof leak",
            urgency="high",
            location_text="Oak Park, IL",
            zip_code="60302",
            qualified=True,
            qualification_score=88,
            ai_summary="Caller has an active roof leak after a storm and wants same-day service in Oak Park.",
            suggested_reply="We can help! Can we call you back in 10 minutes to schedule an estimate?",
            last_contacted_at=datetime.now(timezone.utc) - timedelta(hours=1),
        )
        db.add(lead)
        db.flush()

        call = Call(
            id=uuid.uuid4(),
            business_id=business.id,
            lead_id=lead.id,
            twilio_call_sid="CA_seed_001",
            from_phone="+15555550200",
            to_phone="+15555550199",
            direction="inbound",
            status="completed",
            dial_call_status="no-answer",
            was_answered=False,
            missed_call_recovery_triggered=True,
            started_at=datetime.now(timezone.utc) - timedelta(hours=2),
            ended_at=datetime.now(timezone.utc) - timedelta(hours=2) + timedelta(seconds=25),
            duration_seconds=25,
        )
        db.add(call)
        db.flush()

        messages = [
            Message(
                business_id=business.id,
                lead_id=lead.id,
                call_id=call.id,
                direction="outbound",
                from_phone="+15555550199",
                to_phone="+15555550200",
                body="Hi! Sorry we missed your call to Apex Roofing. What do you need help with, and what's the address or ZIP for the job?",
                created_at=datetime.now(timezone.utc) - timedelta(hours=1, minutes=50),
            ),
            Message(
                business_id=business.id,
                lead_id=lead.id,
                direction="inbound",
                from_phone="+15555550200",
                to_phone="+15555550199",
                body="Hi, we have a bad roof leak at 123 Maple Ave, Oak Park IL 60302. Storm damage, water is coming in.",
                created_at=datetime.now(timezone.utc) - timedelta(hours=1, minutes=45),
            ),
            Message(
                business_id=business.id,
                lead_id=lead.id,
                direction="outbound",
                from_phone="+15555550199",
                to_phone="+15555550200",
                body="Is the leak actively dripping inside right now? And is this a residential or commercial property?",
                created_at=datetime.now(timezone.utc) - timedelta(hours=1, minutes=44),
            ),
            Message(
                business_id=business.id,
                lead_id=lead.id,
                direction="inbound",
                from_phone="+15555550200",
                to_phone="+15555550199",
                body="Yes actively dripping, residential. Need someone today if possible.",
                created_at=datetime.now(timezone.utc) - timedelta(hours=1, minutes=30),
            ),
        ]
        for m in messages:
            db.add(m)

        db.commit()
        print(f"Seed complete. Login: john@apexroofing.example.com / password123")

    finally:
        db.close()


if __name__ == "__main__":
    seed()
