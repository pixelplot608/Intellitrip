import 'dotenv/config'
import express from 'express'
import cors from 'cors'
import mongoose from 'mongoose'

import tripsRouter from './routes/trips.js'
import expensesRouter from './routes/expenses.js'
import balanceRouter from './routes/balance.js'
import settleRouter from './routes/settle.js'
import usersRouter from './routes/users.js'
import { errorHandler } from './middleware/errorHandler.js'

const app = express()
const PORT = process.env.PORT || 3001

// 🔥 FIX: Use MONGO_URI (matches your .env)
const MONGO_URI = process.env.MONGO_URI || 'mongodb://localhost:27017/intellitrip-expense'

app.use(cors({
  origin: process.env.FRONTEND_ORIGIN || 'http://localhost:5173',
  credentials: true
}))
app.use(express.json())

app.use('/api/trips', tripsRouter)
app.use('/api/expenses', expensesRouter)
app.use('/api/balance', balanceRouter)
app.use('/api/settle', settleRouter)
app.use('/api/users', usersRouter)

app.get('/health', (req, res) => res.json({ status: 'ok' }))

app.use(errorHandler)

// 🔥 Connect MongoDB
mongoose.connect(MONGO_URI)
  .then(() => {
    console.log('MongoDB connected successfully')
    app.listen(PORT, () =>
      console.log(`Expense server running on http://localhost:${PORT}`)
    )
  })
  .catch((err) => {
    console.error('MongoDB connection failed:', err)
    process.exit(1)
  })