import express from 'express'
import Expense from '../models/Expense.js'
import Settlement from '../models/Settlement.js'
import Trip from '../models/Trip.js'
import User from '../models/User.js'
import { simplifyDebts } from '../utils/debtSimplification.js'

const router = express.Router()

router.get('/:tripId', async (req, res, next) => {
  try {
    const trip = await Trip.findById(req.params.tripId).populate('members')
    if (!trip) return res.status(404).json({ error: 'Trip not found' })
    const memberIds = trip.members.map(function (m) { return m._id.toString() })
    const paid = {}
    const owed = {}
    memberIds.forEach(function (id) { paid[id] = 0; owed[id] = 0 })
    const expenses = await Expense.find({ tripId: req.params.tripId })
    expenses.forEach(function (ex) {
      const pid = ex.paidBy.toString()
      if (memberIds.includes(pid)) paid[pid] = (paid[pid] || 0) + ex.amount
      ex.splitBetween.forEach(function (s) {
        const uid = s.userId.toString()
        if (memberIds.includes(uid)) owed[uid] = (owed[uid] || 0) + s.amountOwed
      })
    })
    const settlements = await Settlement.find({ tripId: req.params.tripId })
    settlements.forEach(function (s) {
      const from = s.fromUser.toString()
      const to = s.toUser.toString()
      if (memberIds.includes(from)) paid[from] = (paid[from] || 0) - s.amount
      if (memberIds.includes(to)) paid[to] = (paid[to] || 0) + s.amount
    })
    const netBalance = {}
    memberIds.forEach(function (id) { netBalance[id] = (paid[id] || 0) - (owed[id] || 0) })
    const simplified = simplifyDebts(netBalance)
    const withUsers = []
    for (let k = 0; k < simplified.length; k++) {
      const t = simplified[k]
      const fromUser = await User.findById(t.from)
      const toUser = await User.findById(t.to)
      withUsers.push({ from: fromUser, to: toUser, amount: t.amount })
    }
    const balanceList = []
    for (let k = 0; k < memberIds.length; k++) {
      const id = memberIds[k]
      const user = await User.findById(id)
      balanceList.push({ user, net: netBalance[id] })
    }
    res.json({ netBalance: balanceList, suggestedSettlements: withUsers })
  } catch (e) { next(e) }
})

export default router
