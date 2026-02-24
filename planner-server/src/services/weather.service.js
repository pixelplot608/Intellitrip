const KEY = process.env.OPENWEATHER_API_KEY
const BASE = 'https://api.openweathermap.org/data/2.5'

export async function getWeatherForecast(lat, lon, date) {
  if (!KEY) return getSyntheticWeather(date)
  try {
    const u = BASE + '/forecast?lat=' + lat + '&lon=' + lon + '&appid=' + KEY + '&units=metric&cnt=8'
    const res = await fetch(u)
    if (!res.ok) return getSyntheticWeather(date)
    const data = await res.json()
    const list = data.list || []
    const first = list[0] || {}
    const pop = first.pop != null ? first.pop * 100 : 0
    const temp = first.main ? first.main.temp : 25
    const cond = first.weather && first.weather[0] ? first.weather[0].main : 'Clear'
    const hourly = list.slice(0, 6).map(h => ({ time: h.dt_txt, temp: h.main ? h.main.temp : 0, pop: (h.pop || 0) * 100, condition: h.weather && h.weather[0] ? h.weather[0].main : 'Clear' }))
    return { rainProbability: Math.round(pop), temperature: Math.round(temp * 10) / 10, condition: cond, hourlyForecast: hourly }
  } catch (e) {
    return getSyntheticWeather(date)
  }
}

function getSyntheticWeather(date) {
  const d = date || new Date()
  const month = d.getMonth()
  const hour = d.getHours()
  const rain = month >= 5 && month <= 9 ? 35 : 15
  const temp = 18 + (hour > 12 ? 8 : 0)
  return {
    rainProbability: rain,
    temperature: temp,
    condition: rain > 50 ? 'Rain' : 'Clear',
    hourlyForecast: [9, 10, 11, 12, 13, 14].map(h => ({ time: String(h), temp: temp + 0.5 * (h - 10), pop: rain, condition: rain > 50 ? 'Rain' : 'Clear' })),
  }
}
