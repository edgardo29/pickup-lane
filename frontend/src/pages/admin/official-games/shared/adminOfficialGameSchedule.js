// Date input helpers for the official-game forms, which use the device's
// calendar. Create Game reads its dates in the game's time zone instead.

export function clampDate(value) {
  if (!value) {
    return getTodayDate()
  }

  return value < getTodayDate() ? getTodayDate() : value
}

export function getDefaultDate() {
  const date = new Date()
  date.setDate(date.getDate() + 10)
  return toDateInputValue(date)
}

export function getTodayDate() {
  return toDateInputValue(new Date())
}

export function toDateInputValue(date) {
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  return `${year}-${month}-${day}`
}

export function toTimeInputValue(date) {
  const hours = String(date.getHours()).padStart(2, '0')
  const minutes = String(date.getMinutes()).padStart(2, '0')
  return `${hours}:${minutes}`
}
