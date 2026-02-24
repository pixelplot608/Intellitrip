import express from 'express'
import Expense from '../models/Expense.js'
import Trip from '../models/Trip.js'
import { validateAddExpense } from '../middleware/validate.js'

const router = express.Router()

router.post('/add', validateAddExpense, async (req, res, next) => {
  try {
    const { tripId, amount, paidBy, splitBetween, description, category } = req.body
    const trip = await Trip.findById(tripId)
    if (!trip) return res.status(404).json({ error: 'Trip not found' })
    const expense = await Expense.create({
      tripId,
      amount,
      paidBy,
      splitBetween,
      description: (description || '').trim(),
      category: category || 'misc',
    })
    await expense.populate(['paidBy', 'splitBetween.userId'])
    res.status(201).json(expense)
  } catch (e) { next(e) }
})

router.get('/:tripId', async (req, res, next) => {
  try {
    const expenses = await Expense.find({ tripId: req.params.tripId })
      .populate('paidBy')
      .populate('splitBetween.userId')
      .sort({ createdAt: -1 })
    res.json(expenses)
  } catch (e) { next(e) }
})

export default router
