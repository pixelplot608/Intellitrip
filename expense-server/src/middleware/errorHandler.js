export function errorHandler(err, req, res, next) {
  console.error(err)
  if (err.name === 'ValidationError') {
    return res.status(400).json({ error: err.message })
  }
  if (err.name === 'CastError') {
    return res.status(400).json({ error: 'Invalid id' })
  }
  res.status(500).json({ error: 'Internal server error' })
}
