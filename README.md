# LeadRescue AI

Missed-call text-back and lead intake assistant for local service businesses.

## What it does

1. Customer calls your Twilio number
2. Twilio dials your real phone for 20 seconds
3. If you don't answer → caller gets an instant SMS
4. Caller replies with job details
5. AI extracts service type, urgency, location, and score
6. Lead appears in your dashboard

---

## Local Setup

### Prerequisites
- Docker + Docker Compose
- Node 20+ (for frontend dev outside Docker)
- Python 3.12+ (for backend dev outside Docker)

### 1. Configure environment files

```bash
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

Edit `backend/.env` with your Twilio credentials and AI provider key when ready. The stub AI and no Twilio credentials work fine for local development.

### 2. Start with Docker Compose

```bash
docker compose up --build
```

- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API docs: http://localhost:8000/docs

### 3. Run migrations

```bash
docker compose exec backend alembic upgrade head
```

### 4. Seed demo data

```bash
docker compose exec backend python seed.py
```

Login: `john@apexroofing.example.com` / `password123`

---

## Backend development (without Docker)

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env — set DATABASE_URL to a local Postgres
alembic upgrade head
python seed.py
uvicorn app.main:app --reload
```

---

## Frontend development (without Docker)

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

The Vite dev server proxies `/api` to `localhost:8000` automatically.

---

## Twilio Setup

### 1. Buy a Twilio number

In the Twilio console, buy a phone number. This is the number customers call.

### 2. Configure webhooks

Set these on your Twilio number:

| Event | URL |
|---|---|
| Voice webhook (HTTP POST) | `https://yourdomain/api/twilio/voice/incoming` |
| Voice status callback | `https://yourdomain/api/twilio/voice/status` |
| Messaging webhook (HTTP POST) | `https://yourdomain/api/twilio/sms/incoming` |
| Message status callback | `https://yourdomain/api/twilio/sms/status` |

### 3. Update backend/.env

```
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_PHONE_NUMBER=+15555550199
TWILIO_VALIDATE_SIGNATURES=true
PUBLIC_BASE_URL=https://yourdomain
```

### 4. Update your business settings in the dashboard

Set Owner Phone (your real number), Twilio Phone, and the SMS template.

---

## AI Provider Setup

### Option A — OpenAI

```
AI_PROVIDER=openai
OPENAI_API_KEY=sk-...
```

### Option B — Anthropic Claude

```
AI_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-...
```

### Option C — Stub (default, no API key needed)

```
AI_PROVIDER=stub
```

The stub extracts basic keywords without an LLM. Good for testing the pipeline end-to-end.

---

## AWS Deployment (EC2 + RDS)

### Architecture

```
Internet → DuckDNS → EC2 (nginx + Docker Compose)
                            ├── frontend container
                            └── backend container
                     EC2 → RDS PostgreSQL
```

### Steps

1. Launch EC2 (Ubuntu 22.04, t3.small+)
2. Create RDS PostgreSQL 16 in the same VPC; allow port 5432 from EC2 security group only
3. Install Docker on EC2: `curl -fsSL https://get.docker.com | sh`
4. Install Certbot: `sudo apt install certbot python3-certbot-nginx`
5. Configure DuckDNS: point subdomain to EC2 public IP, add cron to update it
6. Get SSL: `sudo certbot --nginx -d yourname.duckdns.org`
7. Copy `nginx/nginx.conf` to `/etc/nginx/sites-available/leadrescue`
8. Clone repo, fill in `.env` files, then:
   ```bash
   docker compose up -d
   docker compose exec backend alembic upgrade head
   docker compose exec backend python seed.py
   ```
9. Point Twilio webhooks at `https://yourname.duckdns.org/api/twilio/...`

---

## Project Structure

```
leadrescue/
├── backend/
│   ├── app/
│   │   ├── api/routes/       # FastAPI route handlers
│   │   ├── core/             # Config, JWT security
│   │   ├── db/models/        # SQLAlchemy ORM models
│   │   ├── schemas/          # Pydantic schemas
│   │   ├── services/         # Twilio, AI, lead, notification logic
│   │   ├── utils/            # Phone normalization, TwiML helpers
│   │   └── main.py
│   ├── alembic/              # Database migrations
│   ├── seed.py
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── api/              # Typed axios client
│       ├── components/       # Shared UI components
│       ├── hooks/            # React Query hooks
│       ├── pages/            # Route pages
│       └── types/            # TypeScript interfaces
├── nginx/nginx.conf
└── docker-compose.yml
```

---

## Demo Script

1. Open dashboard (seed data shows a qualified roofing lead)
2. Call the Twilio number from your phone
3. Let it ring — don't answer the forwarded owner call
4. Watch: lead created, SMS sent to caller
5. Reply: "Need roof leak fixed at 123 Main St in Oak Park, leaking after storm"
6. Refresh dashboard — AI extracted service type, urgency, summary, suggested reply
