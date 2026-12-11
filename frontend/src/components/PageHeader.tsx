import type { LucideIcon } from 'lucide-react'

export default function PageHeader({
  eyebrow,
  title,
  description,
  icon: Icon,
}: {
  eyebrow: string
  title: string
  description: string
  icon: LucideIcon
}) {
  return (
    <div className="mb-6 flex items-start gap-4">
      <div className="hidden rounded-xl bg-teal-50 p-3 text-teal-700 sm:block">
        <Icon size={24} />
      </div>
      <div>
        <p className="mb-1 text-xs font-bold uppercase tracking-[0.18em] text-teal-700">{eyebrow}</p>
        <h1 className="text-2xl font-semibold text-slate-950 sm:text-3xl">{title}</h1>
        <p className="mt-2 max-w-3xl text-sm leading-6 text-slate-600">{description}</p>
      </div>
    </div>
  )
}
