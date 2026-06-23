from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api.routes import auth, business, leads, calls, twilio_voice, twilio_sms

app = FastAPI(title="LeadRescue AI", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL, "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api")
app.include_router(business.router, prefix="/api")
app.include_router(leads.router, prefix="/api")
app.include_router(calls.router, prefix="/api")
app.include_router(twilio_voice.router, prefix="/api")
app.include_router(twilio_sms.router, prefix="/api")


@app.get("/api/health")
def health():
    return {"status": "ok"}
