import { getTimeContext } from './time.service.js'

export function getCrowdLevel(place, date) {
  const ctx = getTimeContext(date || new Date())
  let level = 'Low'
  if (place.isTourist !== false) level = 'Medium'
  if (ctx.weekend) level = level === 'Medium' ? 'High' : 'Medium'
  if (ctx.hourOfDay >= 16 && ctx.hourOfDay <= 20) level = 'Medium'
  if (ctx.holiday) level = 'High'
  return level
}
