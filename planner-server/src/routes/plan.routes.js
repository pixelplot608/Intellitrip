import express from 'express'
import { runPlanner } from '../engine/planner.engine.js'
import Itinerary from '../models/Itinerary.js'

const router = express.Router()

router.get('/tomorrow', async (req, res, next) => {
  try {
    const userId = req.query.userId || req.headers['x-user-id'] || 'default-user'
    const result = await runPlanner(userId)
    res.json({
      updatedItinerary: result.itinerary,
      changesMade: result.changesMade,
      explanation: result.explanation,
      riskScore: result.riskScore,
      indicators: result.indicators,
      oldPlaces: result.oldPlaces,
      newPlaces: result.newPlaces,
    })
  } catch (e) {
    next(e)
  }
})

router.post('/tomorrow/revert', async (req, res, next) => {
  try {
    const userId = req.body.userId || req.query.userId || 'default-user'
    const tomorrow = new Date()
    tomorrow.setDate(tomorrow.getDate() + 1)
    tomorrow.setHours(0, 0, 0, 0)
    const doc = await Itinerary.findOne({ userId, date: tomorrow })
    if (!doc) return res.status(404).json({ error: 'No itinerary found' })
    doc.optimized = false
    doc.reason = null
    doc.changes = []
    doc.explanation = 'Reverted by user'
    await doc.save()
    res.json(doc)
  } catch (e) {
    next(e)
  }
})

export default router
