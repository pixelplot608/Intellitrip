import 'dotenv/config'
import express from 'express'
import cors from 'cors'
import mongoose from 'mongoose'
import planRoutes from './routes/plan.routes.js'
import { errorHandler } from './middleware/errorHandler.js'

const app = express()
const PORT = process.env.PORT || 3002
const MONGODB_URI = process.env.MONGODB_URI || process.env.MONGO_URI || 'mongodb://localhost:27017/intellitrip-planner'

app.use(cors({ origin: process.env.FRONTEND_ORIGIN || 'http://localhost:5173', credentials: true }))
app.use(express.json())

app.use('/api/plan', planRoutes)

app.get('/health', (req, res) => res.json({ status: 'ok' }))
app.use(errorHandler)

mongoose.connect(MONGODB_URI).then(() => {
  app.listen(PORT, () => console.log('Planner server running on http://localhost:' + PORT))
}).catch((err) => {
  console.error('MongoDB connection failed:', err)
  process.exit(1)
})
