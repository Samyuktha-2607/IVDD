import { ShieldAlert } from 'lucide-react'

export default function Disclaimer() {
  return (
    <div className="rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-950">
      <div className="flex gap-3">
        <ShieldAlert className="mt-0.5 shrink-0 text-amber-600" size={18} />
        <p>
          <strong>Research disclaimer:</strong> Docking scores are model-dependent estimates and do not establish pharmacological activity. Hypothesis-generating only.
        </p>
      </div>
    </div>
  )
}
