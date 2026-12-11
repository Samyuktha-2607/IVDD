import { Activity, FlaskConical, Network, ShieldCheck } from 'lucide-react'
import PageHeader from '../components/PageHeader'
import Disclaimer from '../components/Disclaimer'

export default function Methodology() {
  const stages = [
    { icon: FlaskConical, title: 'Ligand and receptor preparation', text: 'The backend accepts supplied PDBQT ligand and receptor paths and executes the real Vina docking workflow.' },
    { icon: Activity, title: 'Docking and scoring', text: 'Vina pose energies are returned with RMSD bounds. Ligand efficiency is calculated only when heavy atom counts are supplied.' },
    { icon: Network, title: 'Network pharmacology', text: 'STRING identifiers are queried and returned nodes are analyzed with NetworkX maximum-clique-derived MCC values.' },
  ]
  return (
    <div className="mx-auto max-w-6xl px-5 py-8 sm:px-8">
      <PageHeader eyebrow="Scientific methodology" title="Purpose and workflow" description="A transparent overview of the computational platform and the limits of interpretation." icon={ShieldCheck} />
      <Disclaimer />
      <div className="mt-6 grid gap-4 md:grid-cols-3">
        {stages.map(({ icon: Icon, title, text }, index) => (
          <article className="card p-6" key={title}>
            <div className="flex items-center justify-between"><div className="grid h-10 w-10 place-items-center rounded-xl bg-teal-50 text-teal-700"><Icon size={19} /></div><span className="text-xs font-bold text-slate-300">0{index + 1}</span></div>
            <h2 className="mt-5 font-semibold">{title}</h2><p className="mt-2 text-sm leading-6 text-slate-600">{text}</p>
          </article>
        ))}
      </div>
      <article className="card mt-6 p-6 sm:p-8">
        <h2 className="text-xl font-semibold">Interpretation boundaries</h2>
        <div className="mt-4 grid gap-6 text-sm leading-7 text-slate-600 md:grid-cols-2">
          <p><strong className="text-slate-900">Docking predictions</strong> are model-dependent estimates. Affinity, RMSD, ligand efficiency and ranking require appropriate context and do not establish pharmacological activity.</p>
          <p><strong className="text-slate-900">Network analysis</strong> identifies graph-based hub candidates. STRING and MCC outputs require biological and experimental follow-up before conclusions can be made.</p>
          <p><strong className="text-slate-900">Targets and ligands</strong> are supplied through API requests. DiscDockNet does not currently expose a verified 16-target or five-ligand catalog.</p>
          <p><strong className="text-slate-900">Results</strong> remain hypothesis-generating and must not be represented as experimentally validated findings.</p>
        </div>
      </article>
    </div>
  )
}
