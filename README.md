# AI Code Review Bot

Paste code (or upload a file), pick a language, and get a review with a quality score,
line-level issues, and a saved history stored in MongoDB.

- **Frontend:** React + Vite + plain CSS
- **Backend:** Python + FastAPI + PyMongo
- **Database:** MongoDB (local or Atlas)
- **AI (optional):** Claude API. Without a key, the rule-based analyzer still works.

## 1. Prerequisites
- Python 3.10+
- Node.js 18+
- MongoDB running locally (`mongodb://localhost:27017`) or a free MongoDB Atlas URI

## 2. Backend (Windows PowerShell)
```powershell
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --port 8000
```
API docs: http://localhost:8000/docs

## 3. Frontend
```powershell
cd frontend
npm install
npm run dev
```
Open http://localhost:5173. Vite proxies `/api` to the backend.

## Endpoints
| Method | Path                | Description                 |
|--------|---------------------|-----------------------------|
| GET    | /api/health         | Health check                |
| POST   | /api/reviews        | Run a review and save it    |
| GET    | /api/reviews        | List recent reviews         |
| GET    | /api/reviews/{id}   | Get one review with issues  |
| DELETE | /api/reviews/{id}   | Delete a review             |

## Extending
- Add rules in `backend/app/analyzer.py` (regex-based, per language).
- Set `ANTHROPIC_API_KEY` in `.env` to add AI findings.
