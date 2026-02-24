/**
 * Synthetic: requiresBooking, slot availability.
 */
export function getBookingStatus(place, date) {
  const requiresBooking = place.requiresBooking !== undefined ? place.requiresBooking : (Math.random() > 0.6)
  const slotsFull = requiresBooking && (Math.random() > 0.7)
  const nextSlot = slotsFull ? null : (new Date(date || new Date()).getHours() + 1) + ':00'
  return {
    requiresBooking,
    slotsFull,
    nextAvailableSlot: nextSlot,
  }
}
