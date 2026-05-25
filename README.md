# Hotel Reservation Assistant

A FastAPI-based hotel assistant that answers questions from an uploaded hotel PDF and manages room reservations with a SQLite database.

## Project Overview

The application provides:

- PDF upload and hotel document question answering
- Chat interface for hotel guests
- Reservation creation, viewing, and cancellation
- SQLite database storage for guests, rooms, and reservations
- Basic PII protection with masked emails and hashed identifiers
- Guardrails against requests for all guest or reservation records

The app can answer uploaded-document questions even when the OpenAI API key is missing or invalid. Full natural-language routing for reservations requires a valid OpenAI API key.

## Tech Stack

- Python 3.10+
- FastAPI
- Uvicorn
- SQLAlchemy
- SQLite
- OpenAI Python SDK
- pdfplumber
- HTML, CSS, and JavaScript frontend

## Folder Structure

```text
hotel-reservation-assistant/
├── app/
│   ├── ai_assistant/
│   │   └── assistant.py
│   ├── api/
│   │   ├── reservation_service.py
│   │   └── routes.py
│   ├── database/
│   │   └── db.py
│   ├── rag/
│   │   └── hotel_rag.py
│   └── config.py
├── data/
│   └── sample_hotel_info.txt
├── uploads/
├── .env.example
├── index.html
├── main.py
├── requirements.txt
├── run.bat
├── run.sh
├── setup.py
├── test_api.py
└── README.md
```

## Requirements

- Python 3.10 or newer
- Internet access during dependency installation
- OpenAI API key for full AI chat and reservation routing

## Setup on Windows

1. Open a terminal in the project folder.

2. Create a virtual environment:

```bat
python -m venv venv
```

3. Activate it:

```bat
venv\Scripts\activate
```

4. Install dependencies:

```bat
pip install -r requirements.txt
```

If pip shows an SSL certificate error on Windows, use:

```bat
pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org -r requirements.txt
```

5. Create the environment file:

```bat
copy .env.example .env
```

6. Edit `.env` and set:

```env
OPENAI_API_KEY=your_openai_api_key_here
```

7. Initialize the project:

```bat
python setup.py
```

8. Start the server:

```bat
python main.py
```

9. Open the app:

```text
http://localhost:8000/
```

## Quick Start on Windows

You can also use:

```bat
run.bat
```

This creates the virtual environment if needed, installs dependencies, runs setup, and starts the server.

## API Endpoints

### Health Check

```http
GET /api/health
```

Example response:

```json
{
  "status": "ok",
  "document_loaded": true,
  "chunks_indexed": 10
}
```

### Chat

```http
POST /api/chat
```

Request:

```json
{
  "message": "What is the cancellation policy?",
  "session_id": "optional-session-id"
}
```

Response:

```json
{
  "response": "Assistant response text",
  "session_id": "session-id"
}
```

### Upload Hotel PDF

```http
POST /api/upload-document
```

Body:

```text
multipart/form-data
file=<hotel-pdf>
```

Response:

```json
{
  "success": true,
  "message": "Document uploaded successfully (10 chunks indexed)"
}
```

## SQLite Database

The application uses SQLite by default:

```env
DATABASE_URL=sqlite:///./hotel_assistant.db
```

## Reservations API

The app includes a simple reservations backend using SQLite. Endpoints:

- `POST /api/reservations` — create a reservation. Requires JSON with `guest_name`, `email`, `room_type`, `check_in`, `check_out`, optional `phone`.
- `GET /api/reservations/{reservation_id}?email=you@example.com` — view a reservation (email verification required).
- `DELETE /api/reservations/{reservation_id}` — cancel a reservation. Send email in JSON body for verification.

Reservation data is stored in `reservations` table in the SQLite database. The assistant can create, view, and cancel reservations via the chat interface or these API endpoints. For development the app seeds sample rooms and a test reservation on startup.


The database is created automatically when the app starts. The app also seeds sample rooms if the `rooms` table is empty.

Tables:

- `guests`
- `rooms`
- `reservations`

To recreate the database from scratch:

```bat
del hotel_assistant.db
python setup.py
```

## Configuration

Configuration is loaded from `.env`.

```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-3.5-turbo
OPENAI_EMBEDDING_MODEL=text-embedding-ada-002

DATABASE_URL=sqlite:///./hotel_assistant.db

DOCUMENT_PATH=./data/hotel_document.pdf
CHUNK_SIZE=500
CHUNK_OVERLAP=100

MAX_DOCUMENT_SIZE_MB=50
ALLOWED_ORIGINS=http://localhost:8000,http://127.0.0.1:8000
```

Do not commit or share `.env`; it contains private credentials.

## Client Usage

1. Open `http://localhost:8000/`.
2. Upload a hotel PDF document.
3. Ask questions about the hotel.
4. Ask to create, view, or cancel reservations.

Example questions:

```text
What amenities does the hotel offer?
What is the cancellation policy?
I want to book a double room from 2026-06-01 to 2026-06-03.
View reservation 1 for guest@example.com.
Cancel reservation 1 for guest@example.com.
```

## Security Notes

- `.env` is ignored by Git and should not be shared.
- Raw email addresses are not shown in reservation responses.
- Email identifiers are hashed for reservation tracking.
- The assistant blocks requests such as "show all guests" or "list all reservations".
- CORS is limited through `ALLOWED_ORIGINS`.

## Troubleshooting

### Upload works but chat shows an OpenAI key error

The key in `.env` is missing, expired, or invalid. Replace `OPENAI_API_KEY` with a valid key and restart the server.

### The page opens as `file:///.../index.html`

Do not open the HTML file directly. Start the backend and open:

```text
http://localhost:8000/
```

### Virtual environment exists but Python is not usable

Delete and recreate the virtual environment:

```bat
rmdir /s /q venv
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### Port 8000 is already in use

Stop the existing server, or run with a different port by editing `main.py`.

## Handoff Checklist

Before giving this project to a client:

- Confirm `.env` is not included.
- Confirm `venv/` is not included.
- Confirm local database files are not included unless sample data is required.
- Include `.env.example`.
- Include this README.
- Include all files under `app/`, plus `main.py`, `index.html`, `requirements.txt`, `setup.py`, `run.bat`, and `run.sh`.
