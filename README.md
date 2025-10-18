KisanAI
========

A two-part web application for farmers:
- Frontend: Flask app with modern UI, multi-language, voice assistant, image diagnosis, market prices, and in-app notifications.
- Backend: FastAPI service integrating Google Gemini for chat and image diagnosis, mock/real market data, and alert checking.

Features
--------
- Chat Assistant: Ask questions in multiple languages; responses shown as text and voice. Stop voice anytime.
- Crop Diagnosis: Upload an image; get a concise diagnosis and guidance.
- Market Prices: Query commodity prices (mock by default; supports data.gov.in when configured).
- Price Alerts: Create threshold alerts; background checker generates in-app notifications.
- Notifications: Header badge, refresh and mark-all-read, delete individual notifications.
- UI/UX: Glassmorphism theme, light/dark toggle (persisted), collapsible sidebar (persisted).
- Language: Webpage translations and content language control; voice language adapts.

Requirements
------------
- Python 3.9+
- Internet access for Google Gemini API; optional data.gov.in API
- Windows PowerShell commands provided below; adapt for other shells

Setup (Windows PowerShell)
-------------------------
```
cd D:\kisanai-20251015T115711Z-1-001\kisanai
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install google-generativeai pillow  # Gemini + image support
# Optional for voice endpoints (backend):
pip install gTTS faster-whisper
```

Create a .env file (recommended):
```
GOOGLE_API_KEY=your_google_api_key
# Optional for real prices:
DATA_GOV_API_KEY=your_data_gov_api_key
```

Run
---
### Backend (FastAPI)
```
$env:GOOGLE_API_KEY = "<your_google_api_key>"
# Optional:
# $env:DATA_GOV_API_KEY = "<your_data_gov_api_key>"
uvicorn farmer_agent_app:app --host 0.0.0.0 --port 8000 --reload
```
- Docs: http://localhost:8000/docs
- Uploads saved to `uploads/`

### Frontend (Flask)
```
.\.venv\Scripts\Activate.ps1
$env:SECRET_KEY = "change-me"
python app2.py
```
- Open: http://localhost:5000
- Use Guest Login or Sign Up (stored in `users_db.json` when using `app2.py`).

Configuration
-------------
- Backend URL is `http://localhost:8000` (set in `API_BASE` in `app.py`/`app2.py`). If you run backend elsewhere, update `API_BASE` accordingly.
- Ports: Frontend 5000; Backend 8000. Change as needed (`app.run(..., port=5050)` or `uvicorn ... --port 9000`).

Key Workflows
-------------
- Chat:
  - Frontend POST `/api/chat` → Backend `/chat` (Gemini). Auto-speak if enabled; Stop Voice button cancels.
- Diagnosis:
  - Frontend POST `/api/diagnose` (multipart) → Backend `/diagnose-image` (Gemini Vision).
- Market Prices:
  - Frontend GET `/api/market-prices` → Backend `/market-prices` (data.gov.in or mock).
- Price Alerts:
  - Frontend POST `/api/price-alerts` → Backend `/price-alerts` (stores in-memory).
  - Background job checks prices every 2 minutes and creates notifications when thresholds match.
- Notifications:
  - Frontend polls `/api/alerts` (badge updates). Visibility-aware 30s polling.
  - Mark read: POST `/api/alerts/read`
  - Delete one: DELETE `/api/alerts/<id>`

UI Tips
-------
- Sidebar: Toggle ☰ to hide/show. State saved in `localStorage`.
- Themes: 🌞/🌙 to switch. Theme saved in `localStorage`.
- Modals: Close or click outside to dismiss. Inputs/results clear on open/close; Chat clears prior result when typing a new question.

Troubleshooting
---------------
- No voice after first play: Auto-speak requires user gesture; we select best voice and resume if paused. Try toggling auto-speak, click anywhere, or switch browser (Chrome/Edge).
- “Server connection error”: Ensure backend is running at `http://localhost:8000`.
- Gemini key error: Set `GOOGLE_API_KEY` in environment or `.env`.
- STT/TTS endpoints 501: Install `gTTS`/`faster-whisper` to enable.
- Excessive alert logs: Polling reduced and paused in background; you can switch to manual refresh only or implement WebSockets.

Project Structure (key files)
----------------------------
```
kisanai/
  app2.py                  # Frontend (preferred)
  app.py                   # Frontend (variant without local JSON auth)
  farmer_agent_app.py      # Backend (FastAPI)
  templates/dashboard.html # Main UI
  templates/login.html     # Login/Signup page
  static/js/translation-voice.js # Voice/translation helper (reference)
  uploads/                 # User uploads & TTS files
  users_db.json            # Local user store for app2.py
  requirements.txt
```

License
-------
This project is for demonstration/educational use. Add an explicit license if needed.


