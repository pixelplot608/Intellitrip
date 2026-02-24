/**
 * Planner engine: load itinerary, fetch real + synthetic data, apply rules, optimize, save, return explanation.
 */
import Itinerary from '../models/Itinerary.js'
import { getWeatherForecast } from '../services/weather.service.js'
import { getTrafficMatrix } from '../services/traffic.service.js'
import { getTimeContext, getTomorrow } from '../services/time.service.js'
import { getCrowdLevel } from '../services/crowd.service.js'
import { getCapacity } from '../services/capacity.service.js'
import { getPlaceHours } from '../services/placeHours.service.js'
import { getBookingStatus } from '../services/booking.service.js'
import { applyRules } from './ruleEngine.js'
import { tagIndoorOutdoor, optimizeOrder, applyReplacements, adjustTimes } from './optimizer.js'

export async function runPlanner(userId) {
  const tomorrow = getTomorrow()
  let itinerary = await Itinerary.findOne({ userId, date: tomorrow }).lean()
  if (!itinerary || !itinerary.places || !itinerary.places.length) {
    itinerary = await seedDefaultItinerary(userId, tomorrow)
  }
  const places = itinerary.places || []
  const lat = places[0] && places[0].lat != null ? places[0].lat : 12.9716
  const lon = places[0] && places[0].lng != null ? places[0].lng : 77.5946

  const weather = await getWeatherForecast(lat, lon, tomorrow)
  const trafficMatrix = await getTrafficMatrix(places)
  const timeContext = getTimeContext(tomorrow)
  const congestionLevel = trafficMatrix.length ? (trafficMatrix.reduce((a, t) => (t.congestionLevel === 'High' ? a + 1 : a), 0) / trafficMatrix.length > 0.5 ? 'High' : 'Medium') : 'Low'

  let tagged = tagIndoorOutdoor(places)
  const crowdLevel = getCrowdLevel(places[0] || {}, tomorrow)
  const capacity = getCapacity(places[0] || {}, tomorrow)
  const placeData = {}
  if (places[0]) {
    const hours = getPlaceHours(places[0], tomorrow)
    placeData.outsideHours = timeContext.hourOfDay < hours.openHour || timeContext.hourOfDay >= hours.closeHour
    placeData.isClosed = hours.isClosed
    placeData.crowdLevel = crowdLevel
  }
  const booking = getBookingStatus(places[0] || {}, tomorrow)

  const actions = applyRules({
    weather,
    traffic: { congestionLevel },
    timeContext,
    placeData,
    capacity,
    booking,
  })

  tagged = await applyReplacements(tagged, actions, tomorrow)
  let optimized = await optimizeOrder(tagged, actions)
  if (optimized.length === 0) optimized = tagged
  optimized = adjustTimes(optimized, tomorrow, actions)

  const riskScore = computeRiskScore(weather, capacity, congestionLevel)
  const explanation = buildExplanation(weather, trafficMatrix, capacity, actions)
  const changes = buildChanges(itinerary.places, optimized, actions)

  const updated = await Itinerary.findOneAndUpdate(
    { userId, date: tomorrow },
    {
      places: optimized,
      optimized: true,
      reason: explanation,
      riskScore,
      weatherImpact: weather.rainProbability > 60 ? 'High rain – outdoor replaced' : weather.temperature > 35 ? 'High temp – afternoon adjusted' : 'Normal',
      trafficImpact: congestionLevel === 'High' ? 'Congestion – order optimized' : 'Normal',
      capacityImpact: capacity.predictedUsage > 70 ? 'High usage – earlier visit suggested' : 'Normal',
      changes,
      explanation,
      indicators: {
        rainProbability: weather.rainProbability,
        temperature: weather.temperature,
        congestionLevel,
        crowdLevel,
        predictedUsage: capacity.predictedUsage,
      },
      updatedAt: new Date(),
    },
    { new: true }
  )

  return {
    itinerary: updated,
    changesMade: changes,
    explanation,
    riskScore,
    indicators: updated.indicators,
    oldPlaces: itinerary.places,
    newPlaces: optimized,
  }
}

function computeRiskScore(weather, capacity, congestionLevel) {
  let s = 0
  if (weather.rainProbability > 60) s += 25
  if (weather.temperature > 35) s += 15
  if (capacity.predictedUsage > 90) s += 30
  else if (capacity.predictedUsage > 70) s += 15
  if (congestionLevel === 'High') s += 20
  return Math.min(100, s)
}

function buildExplanation(weather, trafficMatrix, capacity, actions) {
  const parts = []
  if (weather.rainProbability > 60) {
    parts.push('Rain probability is ' + weather.rainProbability + '%, so outdoor attractions were replaced.')
  }
  if (trafficMatrix.some(t => t.congestionLevel === 'High')) {
    parts.push('Traffic congestion is high, so locations were reordered.')
  }
  if (capacity.predictedUsage > 70) {
    parts.push('Capacity risk is high, suggested earlier visit.')
  }
  if (actions.length > 0 && parts.length === 0) {
    parts.push('Plan was adjusted based on weather, traffic, and capacity.')
  }
  return parts.length ? parts.join(' ') : 'No major changes needed.'
}

function buildChanges(oldPlaces, newPlaces, actions) {
  const changes = []
  actions.forEach(a => {
    changes.push({ type: a.type, reason: a.reason, placeId: null, placeName: null, fromValue: null, toValue: null })
  })
  newPlaces.forEach((p, i) => {
    if (p.replacedFrom) {
      changes.push({ type: 'replaced', placeId: p.placeId, placeName: p.name, reason: 'Replaced outdoor with indoor', fromValue: p.replacedFrom, toValue: p.name })
    }
  })
  return changes
}

async function seedDefaultItinerary(userId, date) {
  const defaultPlaces = [
    { placeId: 'p1', name: 'City Park', type: 'outdoor', lat: 12.9716, lng: 77.5946, durationMins: 60, category: 'park', order: 0 },
    { placeId: 'p2', name: 'Heritage Museum', type: 'indoor', lat: 12.98, lng: 77.60, durationMins: 90, category: 'museum', order: 1 },
    { placeId: 'p3', name: 'Beach View', type: 'outdoor', lat: 12.95, lng: 77.58, durationMins: 45, category: 'beach', order: 2 },
  ]
  const doc = await Itinerary.create({
    userId,
    date,
    places: defaultPlaces,
    optimized: false,
  })
  return doc.toObject ? doc.toObject() : doc
}
