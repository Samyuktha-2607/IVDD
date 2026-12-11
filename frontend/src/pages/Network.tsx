import { useState, type FormEvent } from 'react'
import { BarChart3, Network as NetworkIcon } from 'lucide-react'
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import PageHeader from '../components/PageHeader'
import Disclaimer from '../components/Disclaimer'
import { ErrorMessage, Loading } from '../components/Status'
import { runStringAnalysis } from '../services/api'
import { useApi } from '../hooks/useApi'
import { saveSessionResult } from '../utils/storage'
import type { StringResponse } from '../types/api'

export default function Network() {
  const [identifiers, setIdentifiers] = useState('')
  const [species, setSpecies] = useState(9606)
  const [requiredScore, setRequiredScore] = useState(400)
  const [limit, setLimit] = useState(20)
  const network = useApi<StringResponse>()

  const submit = async (event: FormEvent) => {
    event.preventDefault()
    const proteins = identifiers.split(/[\n,;]+/).map((item) => item.trim()).filter(Boolean)
    if (!proteins.length) {
      await network.execute(async () => { throw new Error('Enter at least one protein or gene identifier.') })
      return
    }
    const result = await network.execute(() => runStringAnalysis({
      identifiers: proteins,
      species,
      required_score: requiredScore,
      mcc_limit: limit,
    }))
    if (result) saveSessionResult('discdocknet.network', result)
  }

  return (
    <div className="mx-auto max-w-6xl px-5 py-8 sm:px-8">
      <PageHeader eyebrow="Protein network" title="STRING and MCC analysis" description="Submit gene or protein identifiers to the implemented STRING NetworkX workflow." icon={NetworkIcon} />
      <Disclaimer />
      <form onSubmit={submit} className="mt-6 grid gap-6 lg:grid-cols-[0.75fr_1.25fr]">
        <section className="card h-fit p-5 sm:p-6">
          <p className="section-label">Network request</p>
          <label className="field mt-4"><span>Identifiers</span>
            <textarea className="input min-h-32 resize-y" value={identifiers} onChange={(event) => setIdentifiers(event.target.value)} placeholder={'MMP13\nADAMTS5\nMMP7'} />
          </label>
          <div className="mt-4 grid gap-4 sm:grid-cols-2">
            <label className="field"><span>NCBI species ID</span><input className="input" type="number" value={species} onChange={(event) => setSpecies(Number(event.target.value))} /></label>
            <label className="field"><span>Required score</span><input className="input" type="number" min="0" max="1000" value={requiredScore} onChange={(event) => setRequiredScore(Number(event.target.value))} /></label>
          </div>
          <label className="field mt-4"><span>MCC hub limit</span><input className="input" type="number" min="1" value={limit} onChange={(event) => setLimit(Number(event.target.value))} /></label>
          <button className="button-primary mt-5 w-full" type="submit" disabled={network.loading}>{network.loading ? 'Analyzing...' : 'Run STRING analysis'}</button>
        </section>

        <section className="card min-h-96 p-5 sm:p-6">
          {network.loading && <Loading label="Fetching STRING network and calculating MCC..." />}
          <ErrorMessage message={network.error} />
          {!network.loading && !network.data && !network.error && (
            <div className="grid h-72 place-items-center text-center">
              <div><BarChart3 className="mx-auto text-slate-300" size={44} /><p className="mt-3 text-sm text-slate-500">Run an analysis to view network statistics and hubs.</p></div>
            </div>
          )}
          {network.data && (
            <div>
              <p className="section-label">Actual response</p>
              <div className="mt-4 grid grid-cols-2 gap-3">
                <div className="metric"><span>Nodes</span><strong>{network.data.node_count}</strong></div>
                <div className="metric"><span>Edges</span><strong>{network.data.edge_count}</strong></div>
              </div>
              {network.data.hubs.length > 0 ? (
                <div className="mt-6">
                  <h3 className="mb-3 text-sm font-semibold text-slate-800">MCC-ranked hubs</h3>
                  <div className="h-72">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={network.data.hubs} layout="vertical" margin={{ left: 10, right: 20 }}>
                        <CartesianGrid strokeDasharray="3 3" horizontal={false} />
                        <XAxis type="number" />
                        <YAxis type="category" dataKey="gene" width={70} tick={{ fontSize: 12 }} />
                        <Tooltip />
                        <Bar dataKey="mcc" name="MCC score" fill="#0d9488" radius={[0, 5, 5, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </div>
              ) : <p className="mt-6 text-sm text-slate-500">No hubs were returned.</p>}
            </div>
          )}
        </section>
      </form>
    </div>
  )
}
