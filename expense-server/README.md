# Trip Expense Splitting API (IntelliTrip)

Backend for the Splitwise-like trip expense feature.

## Setup

1. **MongoDB**  
   Ensure MongoDB is running (e.g. `mongodb://localhost:27017`).

2. **Environment**  
   Copy `.env.example` to `.env` and set:
   - `PORT` – server port (default `3001`)
   - `MONGODB_URI` – MongoDB connection string
   - `FRONTEND_ORIGIN` – frontend URL for CORS (e.g. `http://localhost:5173`)

3. **Install and run**
   ```bash
   npm install
   npm run dev
   ```
   Server runs at `http://localhost:3001`.

## Frontend

In the IntelliTrip frontend (`frontend/`):

- Set `VITE_EXPENSE_API_URL=http://localhost:3001` in `.env` if the API is not on the same host, or leave unset to use that default.
- Nav: **Trip expenses** → create/join trips, add expenses, view balance, settle via UPI.

## API overview

- **Trips:** `POST /api/trips/create`, `GET /api/trips/:tripId`, `POST /api/trips/:tripId/join`
- **Expenses:** `POST /api/expenses/add`, `GET /api/expenses/:tripId`
- **Balance:** `GET /api/balance/:tripId` (net balances + suggested settlements)
- **Settle:** `POST /api/settle` (body: `tripId`, `fromUser`, `toUser`, `amount`)
- **Users:** `GET /api/users`, `POST /api/users` (body: `name`, `email`, optional `upiId`)

QR join URL format: `https://yourapp.com/join/<tripId>`.
