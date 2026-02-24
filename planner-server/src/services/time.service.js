/**
 * Real system date/time. Weekday, weekend, hour, simple holiday detection.
 */
const HOLIDAYS_INDIA = [
  '01-26', '08-15', '10-02', '12-25',
  '01-01', '05-01',
]

export function getTimeContext(date) {
  const d = date || new Date()
  const day = d.getDay()
  const hour = d.getHours()
  const month = d.getMonth()
  const dateNum = d.getDate()
  const mmdd = `${String(month + 1).padStart(2, '0')}-${String(dateNum).padStart(2, '0')}`
  const weekday = day >= 1 && day <= 5
  const weekend = day === 0 || day === 6
  const holiday = HOLIDAYS_INDIA.includes(mmdd)
  return {
    weekday,
    weekend,
    holiday,
    hourOfDay: hour,
    dayOfWeek: day,
    date: d.toISOString().slice(0, 10),
    iso: d.toISOString(),
  }
}

export function getTomorrow() {
  const d = new Date()
  d.setDate(d.getDate() + 1)
  d.setHours(0, 0, 0, 0)
  return d
}
