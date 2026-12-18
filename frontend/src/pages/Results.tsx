import { useEffect, useMemo, useState, type FormEvent } from 'react'
import { BarChart3, Download } from 'lucide-react'
import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import PageHeader from '../components/PageHeader'
import Disclaimer from '../components/Disclaimer'
import { loadSessionResult, downloadJson } from '../utils/storage'
import type { PipelineResponse } from '../types/api'
import {
  calculateLigandEfficiency,
  calculateConsensus,
  getCurcuminMMP13Interactions,
} from '../services/api'
import { useApi } from '../hooks/useApi'
import type {
  LigandEfficiencyResponse,
  ConsensusResponse,
  PLIPResponse,
} from '../types/api'
import { ErrorMessage, Loading } from '../components/Status'

export default function Results() {
  const pipeline = loadSessionResult<PipelineResponse>('discdocknet.pipeline')
  const efficiency = useApi<LigandEfficiencyResponse>()
  const consensus = useApi<ConsensusResponse>()
  const plip = useApi<PLIPResponse>()
  const [affinity, setAffinity] = useState(-7)
  useEffect(() => {
  plip.execute(() => getCurcuminMMP13Interactions())
}, [])
  const [heavyAtoms, setHeavyAtoms] = useState(1)
  const [consensusJson, setConsensusJson] = useState('{"target-a":{"ligand-a":-8,"ligand-b":-7}}')

  const submitEfficiency = (event: FormEvent) => {
    event.preventDefault()
    efficiency.execute(() => calculateLigandEfficiency({
      binding_affinity_kcal_mol: affinity,
      heavy_atom_count: heavyAtoms,
    }))
  }

  const submitConsensus = (event: FormEvent) => {
    event.preventDefault()
    try {
      const scores = JSON.parse(consensusJson) as Record<string, Record<string, number>>
      consensus.execute(() => calculateConsensus({ scores_by_target: scores }))
    } catch {
      consensus.execute(async () => { throw new Error('Consensus JSON is invalid.') })
    }
  }
  const rows = useMemo(() => {
    if (!pipeline) return []
    return Object.entries(pipeline.targets).flatMap(([target, ligands]) =>
      Object.entries(ligands).map(([ligand, result]) => ({
        target,
        ligand,
        affinity: result.best_affinity_kcal_mol,
        efficiency: result.ligand_efficiency,
        confidence: result.target_confidence,
      }))
    )
  }, [pipeline])

  return (
    <div className="mx-auto max-w-6xl px-5 py-8 sm:px-8">
      <PageHeader eyebrow="Analysis results" title="Docking results" description="Actual pipeline responses stored for this browser session." icon={BarChart3} />
      <Disclaimer />

{/* PLIP Molecular Interaction Results */}
<section className="card mt-6 p-5 sm:p-6">
  <div className="flex flex-wrap items-center justify-between gap-3">
    <div>
      <p className="section-label">Static/imported molecular interaction analysis</p>
      <h2 className="mt-2 text-xl font-semibold text-slate-800">
        Curcumin – MMP-13
      </h2>
      <p className="mt-2 inline-flex rounded-full bg-amber-100 px-3 py-1 text-xs font-semibold text-amber-900">
        Legacy preliminary computational artifact — docking provenance incomplete.
      </p>
      <p className="mt-1 text-sm text-slate-500">
        PLIP {plip.data?.experiment.plip_version ?? '3.0.0'} interaction analysis
      </p>
    </div>
    <button
      className="button-secondary"
      onClick={() => plip.execute(() => getCurcuminMMP13Interactions())}
      disabled={plip.loading}
    >
      {plip.loading ? 'Loading...' : 'Refresh interactions'}
    </button>
  </div>

  {plip.loading && <Loading label="Loading molecular interactions..." />}
  <ErrorMessage message={plip.error} />

  {plip.data && (
    <div className="mt-6 space-y-6">
      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <div className="rounded-xl bg-slate-50 p-4">
          <p className="text-xs text-slate-500">Docking score</p>
          <p className="mt-2 text-2xl font-bold">
            {plip.data.experiment.vina_score_kcal_mol.toFixed(3)}
          </p>
          <p className="text-xs font-semibold text-amber-800">Unvalidated preliminary score</p>
          <p className="text-xs text-slate-500">kcal/mol — provenance incomplete</p>
        </div>
        <div className="rounded-xl bg-slate-50 p-4">
          <p className="text-xs text-slate-500">Hydrophobic contacts</p>
          <p className="mt-2 text-2xl font-bold">
            {plip.data.experiment.hydrophobic_contacts}
          </p>
        </div>
        <div className="rounded-xl bg-slate-50 p-4">
          <p className="text-xs text-slate-500">Pi-stacking</p>
          <p className="mt-2 text-2xl font-bold">
            {plip.data.experiment.pi_stacking_interactions}
          </p>
        </div>
        <div className="rounded-xl bg-slate-50 p-4">
          <p className="text-xs text-slate-500">Hydrogen bonds</p>
          <p className="mt-2 text-2xl font-bold">
            {plip.data.experiment.hydrogen_bonds}
          </p>
        </div>
      </div>

      <div>
        <h3 className="font-semibold text-slate-800">
          Hydrophobic interactions
        </h3>
        <div className="mt-3 overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 text-xs uppercase text-slate-500">
              <tr>
                <th className="px-4 py-3">Residue</th>
                <th className="px-4 py-3">Residue number</th>
                <th className="px-4 py-3">Distance</th>
              </tr>
            </thead>
            <tbody>
              {plip.data.hydrophobic_interactions.map((item, index) => (
                <tr key={index} className="border-t border-slate-100">
                  <td className="px-4 py-3 font-medium">{item.residue}</td>
                  <td className="px-4 py-3">{item.residue_number}</td>
                  <td className="px-4 py-3">
                    {item.distance_angstrom.toFixed(2)} Å
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div>
        <h3 className="font-semibold text-slate-800">
          Pi-stacking interactions
        </h3>
        <div className="mt-3 space-y-2">
          {plip.data.pi_stacking_interactions.map((item, index) => (
            <div
              key={index}
              className="flex flex-wrap justify-between gap-2 rounded-lg border border-slate-200 p-3 text-sm"
            >
              <span className="font-medium">
                {item.residue}{item.residue_number}
              </span>
              <span>{item.geometry}</span>
              <span>{item.distance_angstrom.toFixed(2)} Å</span>
            </div>
          ))}
        </div>
      </div>

      <div className="rounded-xl bg-slate-50 p-4 text-sm">
        <h3 className="font-semibold">Interaction summary</h3>
        <p className="mt-2">
          Hydrogen bonds: {plip.data.interpretation.hydrogen_bonds_detected ? 'Detected' : 'Not detected'}
        </p>
        <p>
          Water bridges: {plip.data.interpretation.water_bridges_detected ? 'Detected' : 'Not detected'}
        </p>
        <p>
          Salt bridges: {plip.data.interpretation.salt_bridges_detected ? 'Detected' : 'Not detected'}
        </p>
        <p className="mt-3 text-xs text-slate-500">
          {plip.data.interpretation.evidence_type}
        </p>
      </div>
    </div>
  )}
</section>

      {!pipeline ? (
        <div className="card mt-6 grid min-h-64 place-items-center p-6 text-center">
          <div><p className="font-semibold text-slate-800">No pipeline results available</p><p className="mt-2 text-sm text-slate-500">Run the molecular docking pipeline to create a result set.</p></div>
        </div>
      ) : (
        <div className="mt-6 space-y-6">
          <div className="rounded-xl border border-teal-200 bg-teal-50 p-4 text-sm text-teal-900">
            Results below are from an actual <code>/pipeline/run</code> response stored for this browser session. They are distinct from the static/imported Curcumin–MMP-13 PLIP artifact above.
          </div>
          <div className="flex justify-end">
            <button className="button-secondary" onClick={() => downloadJson('discdocknet-results.json', pipeline)}><Download size={16} /> Export JSON</button>
          </div>
          <section className="card p-5 sm:p-6">
            <p className="section-label">Target-wise binding affinity</p>
            <div className="mt-4 h-80">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={rows} margin={{ left: 5, right: 15 }}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="ligand" tick={{ fontSize: 12 }} />
                  <YAxis tick={{ fontSize: 12 }} />
                  <Tooltip />
                  <Legend />
                  <Bar dataKey="affinity" name="Affinity kcal/mol" fill="#0d9488" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </section>
          <section className="card overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead className="bg-slate-50 text-xs uppercase tracking-wide text-slate-500">
                  <tr><th className="px-5 py-3">Target</th><th className="px-5 py-3">Ligand</th><th className="px-5 py-3">Affinity</th><th className="px-5 py-3">Ligand efficiency</th><th className="px-5 py-3">Confidence</th></tr>
                </thead>
                <tbody>
                  {rows.map((row) => (
                    <tr key={`${row.target}-${row.ligand}`} className="border-t border-slate-100">
                      <td className="px-5 py-4 font-medium">{row.target}</td>
                      <td className="px-5 py-4">{row.ligand}</td>
                      <td className="px-5 py-4">{row.affinity.toFixed(3)} kcal/mol</td>
                      <td className="px-5 py-4">{row.efficiency === null ? 'Not supplied' : `${row.efficiency.toFixed(3)} kcal/mol/HA`}</td>
                      <td className="px-5 py-4"><span className="rounded-full bg-slate-100 px-2.5 py-1 text-xs">{row.confidence}</span></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        </div>
      )}
      <div className="mt-6 grid gap-6 lg:grid-cols-2">
        <section className="card p-5 sm:p-6">
          <p className="section-label">Ligand efficiency</p>
          <form onSubmit={submitEfficiency} className="mt-4 grid gap-3 sm:grid-cols-2">
            <label className="field"><span>Binding affinity (kcal/mol)</span><input className="input" type="number" step="any" value={affinity} onChange={(event) => setAffinity(Number(event.target.value))} /></label>
            <label className="field"><span>Heavy atom count</span><input className="input" type="number" min="1" value={heavyAtoms} onChange={(event) => setHeavyAtoms(Number(event.target.value))} /></label>
            <button className="button-primary sm:col-span-2" type="submit" disabled={efficiency.loading}>{efficiency.loading ? 'Calculating...' : 'Calculate ligand efficiency'}</button>
          </form>
          {efficiency.loading && <Loading label="Calculating..." />}
          <ErrorMessage message={efficiency.error} />
          {efficiency.data && <p className="mt-4 rounded-lg bg-teal-50 p-4 text-sm font-semibold text-teal-900">{efficiency.data.ligand_efficiency.toFixed(4)} kcal/mol per heavy atom</p>}
        </section>

        <section className="card p-5 sm:p-6">
          <p className="section-label">Consensus ranking</p>
          <p className="mt-2 rounded-lg bg-amber-50 p-3 text-xs leading-5 text-amber-900">
            Illustrative placeholder data, not completed docking results. Replace the example JSON only with scores traceable to actual pipeline runs.
          </p>
          <form onSubmit={submitConsensus} className="mt-4">
            <label className="field"><span>Scores by target (JSON)</span><textarea className="input min-h-24 font-mono text-xs" value={consensusJson} onChange={(event) => setConsensusJson(event.target.value)} /></label>
            <button className="button-primary mt-3" type="submit" disabled={consensus.loading}>{consensus.loading ? 'Ranking...' : 'Calculate consensus'}</button>
          </form>
          {consensus.loading && <Loading label="Calculating ranks..." />}
          <ErrorMessage message={consensus.error} />
          {consensus.data && (
            <div className="mt-4 space-y-2">
              {consensus.data.result.consensus.map((item) => (
                <div key={item.ligand} className="flex justify-between rounded-lg border border-slate-200 px-3 py-2 text-sm"><span>{item.ligand}</span><span className="font-medium">Mean rank {item.mean_rank.toFixed(2)}</span></div>
              ))}
            </div>
          )}
        </section>
      </div>
    </div>
  )
}
