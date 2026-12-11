export function saveSessionResult<T>(key: string, value: T) {
  sessionStorage.setItem(key, JSON.stringify(value))
}

export function loadSessionResult<T>(key: string): T | null {
  const stored = sessionStorage.getItem(key)
  if (!stored) return null
  try {
    return JSON.parse(stored) as T
  } catch {
    return null
  }
}

export function downloadJson(filename: string, value: unknown) {
  const blob = new Blob([JSON.stringify(value, null, 2)], {
    type: 'application/json',
  })
  const url = URL.createObjectURL(blob)
  const anchor = document.createElement('a')
  anchor.href = url
  anchor.download = filename
  anchor.click()
  URL.revokeObjectURL(url)
}
