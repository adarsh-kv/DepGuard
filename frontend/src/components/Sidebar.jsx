import { History, LayoutDashboard, Package, ShieldCheck, Upload } from 'lucide-react'
import { API_BASE_URL } from '../services/api'

const NAV_ITEMS = [
  { id: 'overview', label: 'Overview', icon: LayoutDashboard },
  { id: 'new-analysis', label: 'New analysis', icon: Upload },
  { id: 'dependencies', label: 'Dependencies', icon: Package },
  { id: 'history', label: 'Analysis history', icon: History },
]

export default function Sidebar({ page, onNavigate }) {
  return (
    <aside className="bg-sidebar text-slate-300 lg:fixed lg:inset-y-0 lg:left-0 lg:flex lg:w-56 lg:flex-col">
      <div className="flex items-center gap-2 px-4 py-4 lg:py-5">
        <ShieldCheck className="size-5 text-indigo-400" aria-hidden="true" />
        <span className="text-base font-semibold text-white">DepGuard</span>
      </div>

      <nav
        aria-label="Main"
        className="flex gap-1 overflow-x-auto px-2 pb-3 lg:flex-1 lg:flex-col lg:overflow-visible lg:pb-0"
      >
        {NAV_ITEMS.map(({ id, label, icon: Icon }) => {
          const active = page === id
          return (
            <button
              key={id}
              type="button"
              onClick={() => onNavigate(id)}
              aria-current={active ? 'page' : undefined}
              className={`flex shrink-0 items-center gap-2.5 rounded-md px-3 py-2 text-left text-sm transition-colors ${
                active
                  ? 'bg-sidebar-hover font-medium text-white'
                  : 'hover:bg-sidebar-hover hover:text-white'
              }`}
            >
              <Icon className="size-4" aria-hidden="true" />
              {label}
            </button>
          )
        })}
      </nav>

      <div className="hidden border-t border-white/10 px-4 py-3 text-xs text-slate-400 lg:block">
        <p>Maven projects (pom.xml)</p>
        <p className="mt-1 truncate font-mono" title={API_BASE_URL}>
          {API_BASE_URL}
        </p>
      </div>
    </aside>
  )
}
