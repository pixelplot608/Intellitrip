/**
 * Rule engine: apply conditions and produce actions (replace, reorder, reschedule, etc).
 */
export function applyRules(context) {
  const actions = []
  const { weather, traffic, timeContext, placeData, capacity, booking } = context

  if (weather && weather.rainProbability > 60) {
    actions.push({ type: 'replace_outdoor_with_indoor', reason: 'Rain probability is ' + weather.rainProbability + '%, so outdoor attractions were replaced with indoor options.' })
  }

  if (weather && weather.temperature > 35) {
    actions.push({ type: 'avoid_afternoon_outdoor', reason: 'Temperature above 35°C; avoiding afternoon outdoor activities.' })
  }

  if (traffic && traffic.congestionLevel === 'High') {
    actions.push({ type: 'reorder_nearest_first', reason: 'Traffic congestion is high; locations were reordered to minimize travel time.' })
  }

  if (placeData && placeData.crowdLevel === 'High') {
    actions.push({ type: 'move_busy_to_morning', reason: 'Crowd level is high; busy places were moved to morning slots.' })
  }

  if (capacity && capacity.predictedUsage > 70 && capacity.predictedUsage <= 90) {
    actions.push({ type: 'suggest_earlier', reason: 'Capacity risk is high (' + capacity.predictedUsage + '% predicted usage); suggested earlier visit.' })
  }

  if (capacity && capacity.predictedUsage > 90) {
    actions.push({ type: 'move_next_day', reason: 'Capacity at ' + capacity.predictedUsage + '%; activity moved to next day.' })
  }

  if (placeData && placeData.outsideHours) {
    actions.push({ type: 'auto_adjust_time', reason: 'Outside opening hours; time was auto-adjusted.' })
  }

  if (placeData && placeData.isClosed) {
    actions.push({ type: 'auto_reschedule', reason: 'Place is closed on this day; auto-rescheduled.' })
  }

  if (booking && booking.requiresBooking && booking.slotsFull) {
    actions.push({ type: 'replace_place', reason: 'Booking required and slots are full; place was replaced.' })
  }

  return actions
}
