/**
 * Validation helpers for request bodies.
 */
export function validateCreateTrip(req, res, next) {
  const { tripName, createdBy } = req.body
  if (!tripName || typeof tripName !== 'string' || !tripName.trim()) {
    return res.status(400).json({ error: 'tripName is required' })
  }
  if (!createdBy) {
    return res.status(400).json({ error: 'createdBy (userId) is required' })
  }
  next()
}

export function validateJoinTrip(req, res, next) {
  const { userId } = req.body
  if (!userId) {
    return res.status(400).json({ error: 'userId is required' })
  }
  next()
}

export function validateAddExpense(req, res, next) {
  const { tripId, amount, paidBy, splitBetween, description, category } = req.body
  if (!tripId) return res.status(400).json({ error: 'tripId is required' })
  if (typeof amount !== 'number' || amount <= 0) return res.status(400).json({ error: 'amount must be a positive number' })
  if (!paidBy) return res.status(400).json({ error: 'paidBy (userId) is required' })
  if (!Array.isArray(splitBetween)) return res.status(400).json({ error: 'splitBetween must be an array' })
  const valid = splitBetween.every((s) => s && s.userId && typeof s.amountOwed === 'number' && s.amountOwed >= 0)
  if (!valid) return res.status(400).json({ error: 'splitBetween must have userId and amountOwed per item' })
  next()
}

export function validateSettle(req, res, next) {
  const { tripId, fromUser, toUser, amount } = req.body
  if (!tripId || !fromUser || !toUser) return res.status(400).json({ error: 'tripId, fromUser, toUser are required' })
  if (typeof amount !== 'number' || amount <= 0) return res.status(400).json({ error: 'amount must be a positive number' })
  next()
}
