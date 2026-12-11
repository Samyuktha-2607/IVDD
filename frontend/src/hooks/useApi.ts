import { useCallback, useState } from 'react'
import axios from 'axios'

export function useApi<T>() {
  const [data, setData] = useState<T | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const execute = useCallback(async (request: () => Promise<T>) => {
    setLoading(true)
    setError('')
    try {
      const result = await request()
      setData(result)
      return result
    } catch (caught) {
      if (axios.isAxiosError(caught)) {
        const detail = caught.response?.data?.detail
        setError(typeof detail === 'string' ? detail : caught.message)
      } else {
        setError(caught instanceof Error ? caught.message : 'Unexpected request failure')
      }
      return null
    } finally {
      setLoading(false)
    }
  }, [])

  return { data, loading, error, execute, setData }
}
