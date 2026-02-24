import express from 'express'
import User from '../models/User.js'

const router = express.Router()

router.get('/', async (req, res, next) => {
  try {
    const users = await User.find().sort({ name: 1 })
    res.json(users)
  } catch (e) { next(e) }
})

router.post('/', async (req, res, next) => {
  try {
    const { name, email, upiId } = req.body
    if (!name || !email) return res.status(400).json({ error: 'name and email required' })
    let user = await User.findOne({ email: email.trim().toLowerCase() })
    if (user) {
      if (upiId != null) user.upiId = upiId
      if (name) user.name = name.trim()
      await user.save()
      return res.json(user)
    }
    user = await User.create({ name: name.trim(), email: email.trim().toLowerCase(), upiId: upiId || '' })
    res.status(201).json(user)
  } catch (e) { next(e) }
})

router.get('/:id', async (req, res, next) => {
  try {
    const user = await User.findById(req.params.id)
    if (!user) return res.status(404).json({ error: 'User not found' })
    res.json(user)
  } catch (e) { next(e) }
})

export default router
