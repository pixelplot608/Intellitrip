# How to Run IntelliTrip

Run the **backend** (FastAPI) and **frontend** (React + Vite) separately. The frontend proxies `/api` to the backend.

---

## 1. Backend (FastAPI)

### Prerequisites
- Python 3.10+
- (Optional) Amadeus API keys for real flight search — see step 2

### Steps

```bash
cd backend
```

Create a virtual environment (if you don’t have one):

```bash
python -m venv venv
```

Activate it:

- **Windows (PowerShell):** `.\venv\Scripts\Activate.ps1`
- **Windows (CMD):** `venv\Scripts\activate.bat`
- **macOS/Linux:** `source venv/bin/activate`

Install dependencies:

```bash
pip install -r requirements.txt
```

(Optional) Add Amadeus keys for real flight search:

```bash
copy .env.example .env
# Edit .env and set:
# AMADEUS_API_KEY=your_key
# AMADEUS_API_SECRET=your_secret
```

Start the server:

```bash
uvicorn app.main:app --reload --port 8000
```

Backend will be at **http://127.0.0.1:8000**  
- API base: **http://127.0.0.1:8000/api**  
- Health: **http://127.0.0.1:8000/health**

---

## 2. Frontend (React + Vite)

### Prerequisites
- Node.js 18+

### Steps

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the dev server:

```bash
npm run dev
```

Frontend will be at **http://localhost:5173**.  
API calls to `/api/*` are proxied to **http://127.0.0.1:8000** (see `vite.config.ts`).

---

## 3. Use the app

1. Open **http://localhost:5173** in the browser.
2. Log in or register (if required).
3. Use **Flights**, **Hotels**, **Plan Trip**, **Your Plans** (Profile), etc.

---

## 4. Optional: Amadeus flight search

- Copy `backend/.env.example` to `backend/.env`.
- Get keys from [Amadeus for Developers](https://developers.amadeus.com/).
- Set in `backend/.env`:
  - `AMADEUS_API_KEY=your_key`
  - `AMADEUS_API_SECRET=your_secret`
- Restart the backend.  
If keys are missing or invalid, the app uses **mock flights** (demo-safe).

---

## 5. Build frontend for production

```bash
cd frontend
npm run build
```

Static files will be in `frontend/dist`. Serve them with any static host or point your backend to this folder.

---

## Quick reference

| What        | Command / URL |
|------------|----------------|
| Backend    | `cd backend` → `uvicorn app.main:app --reload --port 8000` |
| Frontend   | `cd frontend` → `npm run dev` |
| App in browser | http://localhost:5173 |
| API base   | http://127.0.0.1:8000/api |
