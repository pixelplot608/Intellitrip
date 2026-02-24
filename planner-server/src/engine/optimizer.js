/**
 * Optimizer: tag indoor/outdoor, minimize travel, avoid rule conflicts, produce improved itinerary.
 */
import { getTrafficBetween } from '../services/traffic.service.js'
import { getPlaceHours } from '../services/placeHours.service.js'
import { getTimeContext } from '../services/time.service.js'

const INDOOR_ALTERNATIVES = [
  { placeId: 'indoor-museum', name: 'Local Museum', type: 'indoor', category: 'museum', durationMins: 90 },
  { placeId: 'indoor-mall', name: 'Shopping Mall', type: 'indoor', category: 'mall', durationMins: 120 },
  { placeId: 'indoor-cafe', name: 'Heritage Cafe', type: 'indoor', category: 'restaurant', durationMins: 60 },
]

export function tagIndoorOutdoor(places) {
  return places.map(p => ({
    ...p,
    type: p.type || (p.category && ['museum', 'mall', 'restaurant'].includes(p.category) ? 'indoor' : 'outdoor'),
  }))
}

export async function optimizeOrder(places, actions) {
  const hasReorder = actions.some(a => a.type === 'reorder_nearest_first')
  if (!hasReorder || places.length < 2) return places
  const withCoords = places.filter(p => p.lat != null && p.lng != null)
  if (withCoords.length < 2) return places
  const times = []
  for (let i = 0; i < withCoords.length; i++) {
    for (let j = 0; j < withCoords.length; j++) {
      if (i === j) continue
      const t = await getTrafficBetween(withCoords[i].lat, withCoords[i].lng, withCoords[j].lat, withCoords[j].lng)
      times.push({ from: i, to: j, travelTime: t.travelTime })
    }
  }
  const start = 0
  const order = [start]
  const remaining = withCoords.map((_, i) => i).filter(i => i !== start)
  while (remaining.length > 0) {
    const last = order[order.length - 1]
    let best = remaining[0]
    let bestTime = 999
    for (const r of remaining) {
      const t = times.find(x => x.from === last && x.to === r)
      if (t && t.travelTime < bestTime) {
        bestTime = t.travelTime
        best = r
      }
    }
    order.push(best)
    remaining.splice(remaining.indexOf(best), 1)
  }
  const reordered = order.map(i => ({ ...withCoords[i], order: order.indexOf(i) }))
  const withoutCoords = places.filter(p => p.lat == null || p.lng == null)
  withoutCoords.forEach((p, i) => {
    reordered.push({ ...p, order: reordered.length + i })
  })
  return reordered
}

export function applyReplacements(places, actions, date) {
  let result = [...places]
  const replaceOutdoor = actions.some(a => a.type === 'replace_outdoor_with_indoor')
  if (replaceOutdoor) {
    result = result.map(p => {
      if (p.type === 'outdoor') {
        const alt = INDOOR_ALTERNATIVES.find(a => a.placeId !== p.placeId) || INDOOR_ALTERNATIVES[0]
        return { ...alt, order: p.order, replacedFrom: p.name }
      }
      return p
    })
  }
  const replaceBooking = actions.some(a => a.type === 'replace_place')
  if (replaceBooking) {
    result = result.map(p => {
      if (p.requiresBooking && p.slotsFull) {
        const alt = INDOOR_ALTERNATIVES[0]
        return { ...alt, order: p.order, replacedFrom: p.name }
      }
      return p
    })
  }
  return result
}

export function adjustTimes(places, date, actions) {
  const ctx = getTimeContext(date)
  let hour = 9
  return places.map((p, i) => {
    const hours = getPlaceHours(p, date)
    if (hours.isClosed) return { ...p, suggestedStart: null, suggestedEnd: null }
    let start = Math.max(hour, hours.openHour)
    if (actions.some(a => a.type === 'avoid_afternoon_outdoor') && p.type === 'outdoor' && start >= 12 && start <= 16) {
      start = 10
    }
    const duration = p.durationMins || 60
    const end = Math.min(start + Math.ceil(duration / 60), hours.closeHour)
    const startStr = String(start).padStart(2, '0') + ':00'
    const endStr = String(end).padStart(2, '0') + ':00'
    hour = end + 1
    return { ...p, suggestedStart: startStr, suggestedEnd: endStr }
  })
}
