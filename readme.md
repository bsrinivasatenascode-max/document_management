# Document Management API

Production-ready FastAPI project with JWT authentication, role-based access control, file upload, and background tasks.

## Setup

1. Clone the repository.
2. Create virtual environment: python -m venv venv
3. Activate it and install dependencies: pip install -r requirements.txt
4. Copy .env.example to .env and set your SECRET_KEY.
5. Run database migrations: alembic upgrade head
6. Start server: uvicorn app.main:app --reload

## API Documentation

Visit /docs for interactive Swagger UI.