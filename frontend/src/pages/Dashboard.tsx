import { useEffect, useState } from 'react'
import { Activity, CircleCheck, FlaskConical, Network } from 'lucide-react'
import PageHeader from '../components/PageHeader'
import Disclaimer from '../components/Disclaimer'
import { ErrorMessage, Loading } from '../components/Status'
import { getHealth } from '../services/api'
import { loadSessionResult } from '../utils/storage'
import type { PipelineResponse, StringResponse } from '../types/api'

export default function Dashboard() {
  const [health, setHealth] = useState<{ status: string; disclaimer: string } | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const pipeline = loadSessionResult<PipelineResponse>('discdocknet.pipeline')
  const network = loadSessionResult<StringResponse>('discdocknet.network')

  useEffect(() => {
    getHealth()
      .then(setHealth)
      .catch((caught) => setError(caught instanceof Error ? caught.message : 'Unable to reach backend'))
      .finally(() => setLoading(false))
  }, [])

  const targetCount = pipeline ? Object.keys(pipeline.targets).length : 0
  const ligandCount = pipeline
    ? new Set(Object.values(pipeline.targets).flatMap((ligands) => Object.keys(ligands))).size
    : 0

  return (
    <div className="mx-auto max-w-6xl px-5 py-8 sm:px-8">
      <PageHeader eyebrow="Workspace" title="Research dashboard" description="Live backend status and the most recent in-browser analysis results." icon={Activity} />
      {loading && <Loading label="Checking backend health..." />}
      <ErrorMessage message={error} />
      <Disclaimer />

      <div className="mt-6 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {[
          { label: 'API status', value: health?.status ?? 'Unavailable', icon: CircleCheck },
          { label: 'Docking targets this session', value: targetCount, icon: FlaskConical },
          { label: 'Ligands this session', value: ligandCount, icon: Activity },
          { label: 'Network hubs this session', value: network?.hubs.length ?? 0, icon: Network },
        ].map(({ label, value, icon: Icon }) => (
          <article className="card p-5" key={label}>
            <div className="flex items-center justify-between">
              <p className="text-sm text-slate-500">{label}</p>
              <Icon size={18} className="text-teal-600" />
            </div>
            <p className="mt-3 text-2xl font-semibold text-slate-950">{value}</p>
          </article>
        ))}
      </div>

      <div className="mt-6 grid gap-6 lg:grid-cols-2">
        <article className="card p-6">
          <p className="section-label">Available backend capabilities</p>
          <ul className="mt-4 space-y-3 text-sm text-slate-700">
            <li className="flex justify-between border-b border-slate-100 pb-3"><span>Ligand efficiency</span><span className="font-medium text-teal-700">Available</span></li>
            <li className="flex justify-between border-b border-slate-100 pb-3"><span>Consensus ranking</span><span className="font-medium text-teal-700">Available</span></li>
            <li className="flex justify-between border-b border-slate-100 pb-3"><span>STRING + MCC analysis</span><span className="font-medium text-teal-700">Available</span></li>
            <li className="flex justify-between gap-4"><span>Real Vina pipeline</span><span className="text-right font-medium text-amber-600">Vina executable available — validated docking workflow pending.</span></li>
          </ul>
          <p className="mt-4 text-sm leading-6 text-slate-600">
            Vina is installed, but validated receptor preparation and reproducible docking inputs are still pending.
          </p>
        </article>
        <article className="card p-6">
          <p className="section-label">Data availability</p>
          <p className="mt-4 text-sm leading-7 text-slate-600">
            The backend does not expose a target catalog or ligand catalog endpoint. Docking names and server-side PDBQT paths must be supplied in a pipeline request. No scientific values are inferred or fabricated.
          </p>
        </article>
      </div>
    </div>
  )
}
