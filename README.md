# IntelliTrip

AI-Driven Tourism Agent Planner & Dynamic Itinerary Management Platform.

## Stage 4 (Current) – Simple frontend

- **Frontend:** React (Vite) + TypeScript + Tailwind.
  - **Landing:** Home with links to Plan Trip and Price Forecast.
  - **Plan Trip:** Form (destination, start/end date, budget, interests) → `POST /api/generate-itinerary` → redirect to itinerary result.
  - **Itinerary result:** Day-wise cards with time slots, activities, weather snippet, and estimated hotel price.
  - **Price forecast:** Place + month + year → `GET /api/predict-hotel-price` → show ₹/night.
- **API proxy:** Vite proxies `/api` to `http://localhost:8000`.
- **Backend:** Itinerary generator, ML predict, Hotels (Amadeus), Weather (Open-Meteo).

## Quick start

**Backend**
```bash
cd intellitrip/backend
python -m venv venv && venv\Scripts\activate   # or source venv/bin/activate
pip install -r requirements.txt
python -m ml_training.train_model
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Frontend**
```bash
cd intellitrip/frontend
npm install
npm run dev
```
Open http://localhost:5173 (API calls go to backend via proxy).

- Docs: http://localhost:8000/docs  
- Weather: http://localhost:8000/api/weather?lat=12.97&lon=77.59&days=7  
- Predict: http://localhost:8000/api/predict-hotel-price?place=goa&month=6&year=2025  
- Hotels: http://localhost:8000/api/hotels?city_code=BLR (needs Amadeus keys in .env)  
- Itinerary: `POST /api/generate-itinerary` with JSON body (see docs)

## Project structure

```
intellitrip/
  backend/          # FastAPI
    app/ main.py, config.py, database.py, models/, schemas/, api/, services/, ml/
    data/ travel_forecast_data.csv
    ml_training/ train_model.py
  frontend/         # React + Vite + TypeScript + Tailwind
    src/
      pages/ Home, Planner, ItineraryResult, PriceForecast
      components/ Layout
      api.ts
  README.md
```

## Next stages

- Optimization layer (booking optimizer, cheapest month), polish UI, optional Trip History (with auth).
