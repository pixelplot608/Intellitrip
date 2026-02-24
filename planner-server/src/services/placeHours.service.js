/**
 * Place opening/closing hours. Real if available; else synthetic.
 */
const SYNTHETIC_HOURS = {
  museum: { open: 9, close: 17, closedDays: [0] },
  park: { open: 6, close: 18, closedDays: [] },
  temple: { open: 6, close: 20, closedDays: [] },
  restaurant: { open: 11, close: 23, closedDays: [] },
  mall: { open: 10, close: 22, closedDays: [] },
  beach: { open: 0, close: 24, closedDays: [] },
  attraction: { open: 9, close: 18, closedDays: [] },
}

export function getPlaceHours(place, date) {
  const type = (place.category || place.type || 'attraction').toLowerCase()
  const hours = place.openingHours || SYNTHETIC_HOURS[type] || SYNTHETIC_HOURS.attraction
  const d = date || new Date()
  const day = d.getDay()
  const closedDays = hours.closedDays || []
  const isClosed = closedDays.includes(day)
  const open = hours.open ?? 9
  const close = hours.close ?? 18
  return {
    openHour: open,
    closeHour: close,
    isClosed,
    openTime: `${String(open).padStart(2, '0')}:00`,
    closeTime: `${String(close).padStart(2, '0')}:00`,
  }
}

export function isWithinHours(place, date, hour) {
  const h = getPlaceHours(place, date)
  if (h.isClosed) return false
  return hour >= h.openHour && hour < h.closeHour
}
