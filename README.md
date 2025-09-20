# AI-Assisted To-Do Application

A production-minded AI-assisted to-do application built with FastAPI backend and React frontend, featuring JWT authentication, task management, AI summaries, and real-time WebSocket activity monitoring.

## Features

### Backend (FastAPI)
- **JWT Authentication**: Register, login, and user management with secure password hashing
- **Task CRUD**: Full task management with validation, filtering, and search
- **AI Summaries**: Day and week summaries using Google Gemini API with mock fallback
- **WebSocket Activity**: Real-time activity monitoring with client count
- **Health Monitoring**: System health endpoint with uptime tracking

### Frontend (React + Vite)
- **Authentication UI**: Login and registration forms
- **Task Management**: Create, view, update, and delete tasks
- **AI Summary Panel**: Generate and display day/week summaries
- **Live Activity Widget**: Real-time task statistics via WebSocket
- **Responsive Design**: Modern dark theme with clean UI

## Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+
- Git

### Backend Setup
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate  # Windows: .\.venv\Scripts\activate
pip install -e .
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

### Environment Variables
Create `.env` file in the root directory:
```env
APP_ENV=dev
APP_PORT=8000
JWT_SECRET=your_secure_secret_key_here
JWT_EXPIRE_MIN=30
CORS_ORIGINS=http://localhost:5173
TIMEZONE=UTC
GEMINI_API_KEY=your_gemini_api_key_here  # Optional, uses mock if empty
GEMINI_MODEL=gemini-1.5-flash
RATE_LIMIT_PER_MIN=20
```

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `GET /api/auth/me` - Get current user info

### Tasks
- `GET /api/tasks` - List tasks (with optional status and search filters)
- `POST /api/tasks` - Create new task
- `GET /api/tasks/{id}` - Get specific task
- `PATCH /api/tasks/{id}` - Update task
- `DELETE /api/tasks/{id}` - Delete task

### AI Summaries
- `POST /api/ai/summary/day?date=YYYY-MM-DD` - Generate day summary
- `POST /api/ai/summary/week?start=YYYY-MM-DD` - Generate week summary

### System
- `GET /api/health` - System health check
- `GET /ws/activity` - WebSocket for real-time activity

## Task Model
```json
{
  "id": 1,
  "title": "Task title",
  "description": "Optional description",
  "priority": "low|medium|high",
  "status": "todo|in_progress|done",
  "due_date": "2024-12-19",
  "tags": ["tag1", "tag2"],
  "created_at": "2024-12-19T12:00:00Z",
  "updated_at": "2024-12-19T12:00:00Z"
}
```

## WebSocket Activity
The WebSocket endpoint `/ws/activity` provides real-time updates:
```json
{
  "open": 5,
  "due_today": 2,
  "overdue": 1,
  "clients": 3
}
```

## AI Integration
- Uses Google Gemini API for intelligent task summaries
- Falls back to deterministic mock summaries when API key is not provided
- Summaries focus on deadlines, priorities, and task carry-over

## Security Features
- JWT-based authentication with configurable expiration
- Password hashing with bcrypt
- CORS protection
- Input validation and sanitization
- No secrets in source code

## Development Notes
- In-memory storage for demo purposes (easily replaceable with database)
- Structured error responses
- Comprehensive logging
- Production-ready error handling

## Testing
The application includes smoke tests for core functionality:
```bash
cd backend
python -m pytest app/tests/ -v
```

## Architecture
- **Backend**: FastAPI with async support, Pydantic validation, JWT auth
- **Frontend**: React with Vite, modern hooks, WebSocket integration
- **AI**: Google Gemini integration with graceful fallback
- **Real-time**: WebSocket for live activity monitoring