import { Activity, ArrowRight, FlaskConical, Network, ShieldCheck } from 'lucide-react'
import { Link } from 'react-router-dom'
import Disclaimer from '../components/Disclaimer'

export default function Landing() {
  return (
    <div>
      <section className="relative overflow-hidden bg-navy-950 px-5 py-16 text-white sm:px-8 lg:py-24">
        <div className="hero-grid absolute inset-0 opacity-20" />
        <div className="relative mx-auto max-w-6xl">
          <div className="max-w-3xl">
            <div className="mb-5 inline-flex items-center gap-2 rounded-full border border-teal-300/20 bg-teal-300/10 px-3 py-1.5 text-xs font-semibold text-teal-200">
              <Activity size={14} /> Computational IVDD research platform
            </div>
            <h1 className="text-4xl font-semibold leading-tight sm:text-5xl lg:text-6xl">
              Integrated docking and network analysis
            </h1>
            <p className="mt-5 max-w-2xl text-base leading-7 text-slate-300 sm:text-lg">
              DiscDockNet connects molecular docking, ligand efficiency scoring, protein interaction networks and MCC hub analysis for intervertebral disc degeneration research.
            </p>
            <div className="mt-8 flex flex-wrap gap-3">
              <Link to="/docking" className="button-primary">
                Start an analysis <ArrowRight size={17} />
              </Link>
              <Link to="/methodology" className="button-secondary">View methodology</Link>
            </div>
          </div>
        </div>
      </section>

      <section className="mx-auto max-w-6xl px-5 py-10 sm:px-8">
        <Disclaimer />
        <div className="mt-8 grid gap-4 md:grid-cols-3">
          {[
            { icon: FlaskConical, title: 'Molecular docking', text: 'Run supplied PDBQT receptor and ligand paths through the FastAPI Vina pipeline.' },
            { icon: Network, title: 'Network pharmacology', text: 'Analyze STRING identifiers and rank hubs using NetworkX clique-derived MCC scores.' },
            { icon: ShieldCheck, title: 'Transparent scoring', text: 'Ligand efficiency and target confidence are retained beside model-dependent results.' },
          ].map(({ icon: Icon, title, text }) => (
            <article key={title} className="card p-6">
              <div className="mb-5 grid h-11 w-11 place-items-center rounded-xl bg-teal-50 text-teal-700"><Icon size={21} /></div>
              <h2 className="font-semibold text-slate-950">{title}</h2>
              <p className="mt-2 text-sm leading-6 text-slate-600">{text}</p>
            </article>
          ))}
        </div>

        <div className="mt-10 grid gap-6 lg:grid-cols-[1.4fr_1fr]">
          <article className="card p-6">
            <p className="section-label">Research context</p>
            <h2 className="mt-2 text-xl font-semibold">Understanding intervertebral disc degeneration</h2>
            <p className="mt-3 text-sm leading-7 text-slate-600">
              IVDD involves structural and biochemical changes in the intervertebral disc. DiscDockNet provides a computational workspace for prioritizing hypotheses; it does not establish efficacy or replace experimental validation.
            </p>
          </article>
          <article className="card p-6">
            <p className="section-label">Highlighted research targets</p>
            <div className="mt-4 space-y-3">
              {['MMP-13', 'ADAMTS-5', 'MMP-7'].map((target) => (
                <div key={target} className="flex items-center justify-between rounded-lg border border-slate-200 px-4 py-3">
                  <span className="font-semibold text-slate-800">{target}</span>
                  <span className="text-xs text-slate-400">Research context</span>
                </div>
              ))}
            </div>
          </article>
        </div>
      </section>
    </div>
  )
}
