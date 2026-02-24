import express from 'express'
import Settlement from '../models/Settlement.js'
import { validateSettle } from '../middleware/validate.js'

const router = express.Router()

router.post('/', validateSettle, async (req, res, next) => {
  try {
    const tripId = req.body.tripId
    const fromUser = req.body.fromUser
    const toUser = req.body.toUser
    const amount = req.body.amount
    const settlement = await Settlement.create({ tripId, fromUser, toUser, amount })
    await settlement.populate(['fromUser', 'toUser'])
    res.status(201).json(settlement)
  } catch (e) { next(e) }
})

export default router
