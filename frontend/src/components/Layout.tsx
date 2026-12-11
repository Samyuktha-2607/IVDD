import { NavLink, Outlet } from 'react-router-dom'
import {
  Activity,
  FlaskConical,
  Home,
  Network,
  Info,
  TableProperties,
  Menu,
  X,
} from 'lucide-react'
import { useState } from 'react'

const links = [
  { to: '/', label: 'Overview', icon: Home },
  { to: '/dashboard', label: 'Dashboard', icon: Activity },
  { to: '/docking', label: 'Docking', icon: FlaskConical },
  { to: '/network', label: 'Network', icon: Network },
  { to: '/results', label: 'Results', icon: TableProperties },
  { to: '/methodology', label: 'Methodology', icon: Info },
]

export default function Layout() {
  const [open, setOpen] = useState(false)
  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      <aside className={`sidebar ${open ? 'translate-x-0' : '-translate-x-full'} lg:translate-x-0`}>
        <div className="flex h-20 items-center justify-between px-5">
          <NavLink to="/" className="flex items-center gap-3" onClick={() => setOpen(false)}>
            <div className="grid h-10 w-10 place-items-center rounded-xl bg-teal-400 text-navy-950">
              <Activity size={22} strokeWidth={2.5} />
            </div>
            <div>
              <p className="font-semibold text-white">DiscDockNet</p>
              <p className="text-[11px] uppercase tracking-[0.18em] text-slate-400">IVDD Research</p>
            </div>
          </NavLink>
          <button className="text-slate-300 lg:hidden" onClick={() => setOpen(false)} aria-label="Close menu">
            <X size={20} />
          </button>
        </div>
        <nav className="mt-4 space-y-1 px-3">
          {links.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              end={to === '/'}
              onClick={() => setOpen(false)}
              className={({ isActive }) =>
                `nav-item ${isActive ? 'nav-item-active' : ''}`
              }
            >
              <Icon size={18} />
              {label}
            </NavLink>
          ))}
        </nav>
        <div className="absolute bottom-5 left-5 right-5 rounded-xl border border-white/10 p-4">
          <p className="text-xs font-medium text-teal-300">Research environment</p>
          <p className="mt-1 text-xs leading-relaxed text-slate-400">Computational hypotheses only</p>
        </div>
      </aside>

      {open && <button className="fixed inset-0 z-30 bg-slate-950/40 lg:hidden" onClick={() => setOpen(false)} aria-label="Close menu" />}
      <main className="lg:pl-64">
        <header className="sticky top-0 z-20 flex h-16 items-center justify-between border-b border-slate-200 bg-white/90 px-5 backdrop-blur lg:px-8">
          <button className="rounded-lg p-2 text-slate-700 lg:hidden" onClick={() => setOpen(true)} aria-label="Open menu">
            <Menu size={21} />
          </button>
          <p className="hidden text-sm font-medium text-slate-500 sm:block">Integrated molecular docking and network analysis</p>
          <div className="flex items-center gap-2 text-xs font-medium text-emerald-700">
            <span className="h-2 w-2 rounded-full bg-emerald-500" />
            Backend API
          </div>
        </header>
        <Outlet />
      </main>
    </div>
  )
}
