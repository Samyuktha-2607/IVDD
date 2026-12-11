import { AlertCircle, LoaderCircle } from 'lucide-react'

export function Loading({ label = 'Processing request...' }: { label?: string }) {
  return (
    <div className="flex items-center gap-2 rounded-lg border border-slate-200 bg-slate-50 px-4 py-3 text-sm text-slate-600">
      <LoaderCircle className="animate-spin text-teal-600" size={18} />
      {label}
    </div>
  )
}

export function ErrorMessage({ message }: { message: string }) {
  if (!message) return null
  return (
    <div className="flex items-start gap-2 rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
      <AlertCircle className="mt-0.5 shrink-0" size={18} />
      <span>{message}</span>
    </div>
  )
}
