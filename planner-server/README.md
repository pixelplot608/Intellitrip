# Smart Adaptive Travel Planner (IntelliTrip)

Backend for the hybrid real + synthetic data planner. Optimizes tomorrow's itinerary using weather, traffic, time, crowd, capacity, and booking rules.

## Setup

1. **MongoDB**  
   Ensure MongoDB is running (e.g. `mongodb://localhost:27017`).

2. **Environment**  
   Copy `.env.example` to `.env`:
   - `PORT` – server port (default `3002`)
   - `MONGODB_URI` – MongoDB connection string
   - `FRONTEND_ORIGIN` – frontend URL for CORS
   - `OPENWEATHER_API_KEY` – (optional) OpenWeatherMap API key for real weather
   - `GOOGLE_MAPS_API_KEY` or `MAPBOX_ACCESS_TOKEN` – (optional) for real traffic
   - `TRAFFIC_PROVIDER` – `google` or `mapbox`

3. **Install and run**
   ```bash
   npm install
   npm run dev
   ```
   Server runs at `http://localhost:3002`.

## API

- **GET /api/plan/tomorrow?userId=xxx**  
  Runs the planner for tomorrow: loads or seeds itinerary, fetches weather/traffic/time, applies rules, optimizes, saves. Returns:
  - `updatedItinerary` – saved itinerary with places, riskScore, explanation, indicators
  - `changesMade` – list of change records
  - `explanation` – human-readable summary
  - `riskScore` – 0–100
  - `indicators` – rainProbability, temperature, congestionLevel, crowdLevel, predictedUsage
  - `oldPlaces` / `newPlaces` – before and after

- **POST /api/plan/tomorrow/revert**  
  Body: `{ userId }`. Reverts tomorrow's itinerary to non-optimized state.

## Data sources

- **Real:** OpenWeatherMap (weather), Google Maps or Mapbox (traffic), system date/time, place hours (if provided).
- **Synthetic:** Crowd level (weekend/evening/tourist), capacity (usage %), booking (slots), place hours when not available.

## Rules (summary)

- Rain > 60% → replace outdoor with indoor
- Temp > 35°C → avoid afternoon outdoor
- High congestion → reorder nearest-first
- High crowd → move busy places to morning
- Predicted usage > 70% → suggest earlier; > 90% → move to next day
- Outside hours / closed / booking full → adjust or replace
