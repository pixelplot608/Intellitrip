const GOOGLE_KEY = process.env.GOOGLE_MAPS_API_KEY
const MAPBOX_TOKEN = process.env.MAPBOX_ACCESS_TOKEN
const P = process.env.TRAFFIC_PROVIDER || 'google'

export async function getTrafficBetween(originLat, originLon, destLat, destLon) {
  if (P === 'google' && GOOGLE_KEY) {
    try {
      const u = 'https://maps.googleapis.com/maps/api/directions/json?origin=' + originLat + ',' + originLon + '&destination=' + destLat + ',' + destLon + '&key=' + GOOGLE_KEY
      const res = await fetch(u)
      if (!res.ok) return syn()
      const data = await res.json()
      if (data.status !== 'OK' || !data.routes || !data.routes.length) return syn()
      const leg = data.routes[0].legs[0]
      const sec = (leg.duration_in_traffic && leg.duration_in_traffic.value) || (leg.duration && leg.duration.value) || 1800
      const delay = Math.max(0, sec - (leg.duration && leg.duration.value || sec))
      const level = delay > 600 ? 'High' : delay > 300 ? 'Medium' : 'Low'
      return { travelTime: Math.round(sec / 60), delay: Math.round(delay / 60), congestionLevel: level }
    } catch (e) {
      return syn()
    }
  }
  if (P === 'mapbox' && MAPBOX_TOKEN) {
    try {
      const u = 'https://api.mapbox.com/directions/v5/mapbox/driving/' + originLon + ',' + originLat + ';' + destLon + ',' + destLat + '?access_token=' + MAPBOX_TOKEN
      const res = await fetch(u)
      if (!res.ok) return syn()
      const data = await res.json()
      const leg = data.routes && data.routes[0] && data.routes[0].legs && data.routes[0].legs[0]
      if (!leg) return syn()
      const mins = Math.round(leg.duration / 60)
      const d = Math.round(leg.duration * 0.2 / 60)
      return { travelTime: mins, delay: d, congestionLevel: d > 10 ? 'High' : d > 5 ? 'Medium' : 'Low' }
    } catch (e) {
      return syn()
    }
  }
  return syn()
}

function syn() {
  return { travelTime: 25, delay: 5, congestionLevel: 'Medium' }
}

export async function getTrafficMatrix(places) {
  const out = []
  for (let i = 0; i < places.length - 1; i++) {
    const a = places[i]
    const b = places[i + 1]
    const t = await getTrafficBetween(a.lat, a.lng, b.lat, b.lng)
    out.push({ from: a.placeId, to: b.placeId, travelTime: t.travelTime, delay: t.delay, congestionLevel: t.congestionLevel })
  }
  return out
}
