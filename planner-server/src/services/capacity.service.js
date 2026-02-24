/**
 * Synthetic capacity: maxVisitorsPerDay, predictedUsage %. Weekend +40%, Holiday +30%, Afternoon +20%, Popular +30%.
 * usage > 70 = HIGH RISK, > 90 = FULL.
 */
import { getTimeContext } from './time.service.js'

export function getCapacity(place, date) {
  const ctx = getTimeContext(date || new Date())
  const maxVisitorsPerDay = place.maxVisitorsPerDay || 5000
  const maxVehiclesPerDay = place.maxVehiclesPerDay || 500
  let predictedUsage = 40
  if (ctx.weekend) predictedUsage += 40
  if (ctx.holiday) predictedUsage += 30
  if (ctx.hourOfDay >= 12 && ctx.hourOfDay <= 17) predictedUsage += 20
  if (place.isPopular !== false) predictedUsage += 30
  predictedUsage = Math.min(100, predictedUsage)
  let risk = 'Low'
  if (predictedUsage > 90) risk = 'Full'
  else if (predictedUsage > 70) risk = 'High'
  else if (predictedUsage > 50) risk = 'Medium'
  return {
    maxVisitorsPerDay,
    maxVehiclesPerDay,
    predictedUsage,
    risk,
  }
}
