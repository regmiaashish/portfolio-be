# Aashish Regmi

Backend-focused full-stack developer based in Kathmandu, Nepal.

## Summary

Backend-focused full-stack developer at Fagoon AI. I design multi-tenant SaaS backends (PostgreSQL
row-level security, payments, background workers) and wire AI into them: voice agents, RAG and
tool-calling assistants, with Python, FastAPI and Next.js.

## Skills

- Backend: Python, FastAPI, Django, Pydantic, SQLAlchemy, asyncpg, Alembic, PostgreSQL, Row-level
  security, pgvector, MongoDB, Redis, Celery, ARQ, Socket.IO, SQL.
- AI integration: OpenAI, Gemini, Claude, Ollama, LangChain, RAG, Tool calling, ElevenLabs,
  Twilio, WhatsApp Cloud API.
- Frontend: TypeScript, React, Next.js, Tailwind.
- Infrastructure: Docker, nginx, GitHub Actions, GCP, Cloud Run, Google Cloud Storage, IBM Cloud
  Object Storage, NeonDB, Stripe, eSewa, Khalti, Fonepay, JWT, Argon2.

## Projects

1. Connect (Multi-tenant SaaS platform): One workspace that gives small businesses in 25
   industries a website, bookings, products, orders, CRM and payments. A FastAPI modular monolith
   with PostgreSQL row-level security, an outbox and workers, and Stripe and Fonepay payments.
   Stack: FastAPI, Python, PostgreSQL, Row-level security, asyncpg, Alembic, Redis, ARQ workers,
   Stripe, Fonepay, S3 / MinIO, Neon, pytest + testcontainers, Next.js. My role: Co-built the
   backend with one other developer (about half of the commits and ~50k lines); the Next.js
   frontend is a teammate's. I built the first identity and auth layer, most of the scheduling
   engine, payments, forms, notifications, CRM, tenants and billing, and a later batch of team
   roles, invitations and audit, orders, analytics, branches and version history. Result: Deployed
   and going through acceptance testing: about 47k lines of Python, 350+ API routes, 67 hand-
   written migrations and roughly 620 tests that run against a real PostgreSQL in CI.
2. CallingAgent.AI (Multi-tenant AI voice calling platform): SaaS where each agency runs its own
   AI voice agent to call its leads: an isolated database per agency, one-click ElevenLabs and
   Twilio setup, and transcripts, summaries, sentiment and recordings saved after every call.
   Stack: FastAPI, Python, MongoDB, Redis, Celery, ElevenLabs, Twilio, Gemini, OpenAI TTS, Google
   Cloud Storage, JWT, Docker, nginx. My role: Rebuilt it as a multi-tenant platform in 2026
   (every commit this year is mine) and deployed it with Docker and nginx. The Next.js frontend is
   a teammate's; I integrated and served it. Result: Running on Fagoon's infrastructure, with a
   technical summary and deployment runbook for the team.
3. Adrenaline (Multi-tenant gym SaaS + member app): Gym platform that connects members, trainers
   and owners: trainer-built plans, logged and trainer-verified workouts that earn points,
   bookings, QR check-in, a 24/7 AI coach, eSewa and Khalti payments, and owner dashboards for
   salaries and cash flow. Stack: FastAPI, Python, PostgreSQL, Row-level security, SQLAlchemy,
   Alembic, pgvector, Gemini, Claude, eSewa, Khalti, Firebase FCM, Docker, Cloud Build, Cloud Run.
   My role: Largest contributor on a shared team, from its first version as Gains Garage to the
   Adrenaline release. I moved it from a MongoDB database per gym to one PostgreSQL database with
   row-level security, and built workout, meal and water logging, gamification and leaderboards,
   bookings, payments and subscriptions, trainer salaries, the AI coach, QR door check-in and the
   Play Store release. Result: Live as Adrenaline, with the member app on the App Store and Google
   Play; 71 migrations across about 29 modules.
4. Essential RMS (Multi-tenant restaurant POS): Restaurant POS and operations backend: orders with
   modifiers routed to the kitchen, split bills, end-of-day cash-up, reservations with QR check-
   in, staff rosters, stock and expenses, with Stripe subscriptions. Stack: FastAPI, Python,
   PostgreSQL, Row-level security, asyncpg, Alembic, Redis, Stripe, Firebase FCM, Argon2 + JWT,
   structlog, Docker, GitHub Actions. My role: Majority contributor after a teammate built the MVP
   core (orders, bills, end of day). I built the workforce module, push notifications, dashboards,
   reservations, rosters, prep timers, expenses and cash flow, the stock ledger, purchases, Stripe
   subscription handling and the Play Store review build. Result: MVP complete and the companion
   app through Play Store review: 67 migrations and about 480 tests.
5. Fagoon Upgrade (Open-source AI platform): A self-hosted AI platform: drag-and-drop workflow
   building, WhatsApp agent deployment and local LLM integration. Stack: FastAPI, Python, Docker,
   OpenAI, Gemini, Ollama, Twilio.
6. AI home-design backend (Generative AI + cost estimation): Backend for an AI home-design app:
   Gemini room restyling and 3D floor-plan renders on durable job workers, RAG over an admin-
   curated library, and deterministic construction cost estimates from versioned price catalogues.
   Stack: FastAPI, Python, PostgreSQL, pgvector, asyncpg, Alembic, Redis, Gemini, MinIO, IBM Cloud
   Object Storage, ReportLab, Pillow, Argon2 + JWT, Docker. My role: Built the whole backend
   myself, for a Fagoon client. Result: Deployed for the client: 20 migrations and 38 test files.
7. Real-estate AI calling backend (AI voice agent for lead calls): Backend for a real-estate
   agency's AI outbound calls: lead import from CSV and PDF, instant, bulk and scheduled calls
   through ElevenLabs and Twilio, post-call analysis and Stripe subscription billing. Stack:
   FastAPI, Python, MongoDB, ElevenLabs, Twilio, APScheduler, Stripe, Google Cloud Storage,
   pdfplumber, SlowAPI, JWT, Docker. My role: Wrote about three quarters of it, from the first
   commit. Result: Feature-complete in May 2026 and Dockerised for deployment.
8. Cricket academy site + AI assistant (Full-stack website with AI chatbot): Website for a cricket
   academy (programmes, fees, gallery, hall of fame) with an enquiry form, an admin follow-up
   dashboard and a Gemini assistant that answers only from published content. Stack: FastAPI,
   Python, PostgreSQL, asyncpg, Alembic, Redis, Gemini, Next.js, React, Tailwind, Docker, nginx.
   My role: Built the backend and the frontend myself. Result: Live in production for the academy,
   with strict typing and 33 unit tests.
9. Jarvis voice assistant (Desktop app): A desktop voice assistant with speech recognition and
   text to speech. Stack: Python, SpeechRecognition, pyttsx3.
10. Cricket management system (Web application): Team, player and match management with JWT
   authentication. Stack: Python, Django, MySQL, JWT.

## Career

- Full-stack developer (backend focus), Fagoon AI (now): Designing and running multi-tenant SaaS
  backends at Fagoon AI: a gym platform (Adrenaline), a restaurant POS and an AI voice calling
  platform. Core contributor to Fagoon Upgrade, an open-source, self-hosted AI platform.
- Backend developer intern, Fagoon AI (2026): Built production APIs for the gym platform now
  called Adrenaline and an AI calling backend for a real-estate agency, integrating ElevenLabs,
  Twilio and Stripe.
- Python / Django intern, Treeleaf Technologies (2024): Built REST APIs and candlestick charts for
  Bluerock, a stock trading platform, and worked on a FastAPI backend for PDF plagiarism and
  grammar analysis.
