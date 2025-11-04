# Salon AI Assistant

A human-in-the-loop AI system for managing salon customer inquiries.

## Features

- AI-powered call handling using LiveKit
- Automated response system with human supervisor fallback
- Knowledge base learning and management
- Simple admin interface for supervisors
- Request lifecycle management (Pending → Resolved/Unresolved)

## Setup

1. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
Create a `.env` file with:
```
LIVEKIT_API_KEY=your_api_key
LIVEKIT_API_SECRET=your_api_secret
```

4. Run the application:
```bash
cd app
uvicorn main:app --reload
```

5. Access the application:
Open http://localhost:8000 in your browser

## Project Structure

```
app/
├── main.py              # FastAPI application
├── models/
│   └── database.py      # Database models
├── services/
│   └── ai_agent.py      # AI agent implementation
├── static/
│   └── app.js          # Frontend JavaScript
└── templates/
    └── index.html      # Frontend HTML template
```

## Architecture

- FastAPI backend with SQLite database
- LiveKit for call handling
- Simple HTML/JavaScript frontend
- RESTful API endpoints
- Automatic timeout handling for pending requests

## Scaling Considerations

- Replace SQLite with PostgreSQL for production
- Add Redis for caching
- Implement proper queue system for requests
- Add authentication for supervisors
- Implement proper SMS/notification system
- Add monitoring and logging