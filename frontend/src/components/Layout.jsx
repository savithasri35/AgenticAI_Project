import { useState } from 'react'
import { NavLink, Outlet, useLocation } from 'react-router-dom'
import {
  LayoutDashboard, FileText, Target, Map, BookOpen, GraduationCap, UserCircle, LogOut,
  Menu, X, Sparkles, Moon, Sun, BrainCircuit
} from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import { useTheme } from '../context/ThemeContext'

const navItems = [
  { to: '/', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/resume', label: 'Resume Analyzer', icon: FileText },
  { to: '/skill-gap', label: 'Skill Gap', icon: Target },
  { to: '/roadmap', label: 'Roadmap', icon: Map },
  { to: '/resources', label: 'Courses & Projects', icon: BookOpen },
  { to: '/quiz', label: 'Skill Quiz', icon: GraduationCap },
  { to: '/profile', label: 'Profile', icon: UserCircle },
]

export default function Layout() {
  const [mobileOpen, setMobileOpen] = useState(false)
  const { user, logout } = useAuth()
  const { theme, toggleTheme } = useTheme()
  const location = useLocation()

  const title = navItems.find((n) => n.to === location.pathname)?.label || 'SkillBridge AI'

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-100">
      <div className="flex">
        {/* Sidebar */}
        <aside className={`fixed inset-y-0 left-0 z-40 w-72 transform border-r border-slate-200/70 dark:border-slate-800 bg-white/90 dark:bg-slate-900/90 backdrop-blur transition-transform duration-200 lg:translate-x-0 lg:static lg:flex lg:flex-col ${mobileOpen ? 'translate-x-0' : '-translate-x-full'}`}>
          <div className="h-full flex flex-col">
            <div className="px-6 py-5 border-b border-slate-200/70 dark:border-slate-800">
              <div className="flex items-center gap-3">
                <div className="h-10 w-10 rounded-xl bg-gradient-to-br from-indigo-600 to-violet-600 flex items-center justify-center text-white shadow-glow">
                  <BrainCircuit size={22} />
                </div>
                <div>
                  <div className="font-bold text-lg leading-tight">SkillBridge AI</div>
                  <div className="text-xs text-slate-500 dark:text-slate-400">Career readiness platform</div>
                </div>
              </div>
            </div>

            <nav className="flex-1 p-4 space-y-1 overflow-y-auto">
              {navItems.map((item) => {
                const Icon = item.icon
                return (
                  <NavLink
                    key={item.to}
                    to={item.to}
                    end={item.to === '/'}
                    onClick={() => setMobileOpen(false)}
                    className={({ isActive }) =>
                      `flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition ${
                        isActive
                          ? 'bg-indigo-50 text-indigo-700 dark:bg-indigo-500/10 dark:text-indigo-300 border border-indigo-200/60 dark:border-indigo-500/20'
                          : 'text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800/80'
                      }`
                    }
                  >
                    <Icon size={18} />
                    {item.label}
                  </NavLink>
                )
              })}
            </nav>

            <div className="p-4 border-t border-slate-200/70 dark:border-slate-800">
              <div className="mb-3 px-3 py-2 rounded-xl bg-slate-50 dark:bg-slate-800/60">
                <div className="text-sm font-medium truncate">{user?.full_name || user?.email || 'Student'}</div>
                <div className="text-xs text-slate-500 dark:text-slate-400 truncate">{user?.email}</div>
              </div>
              <button onClick={logout} className="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium text-rose-600 dark:text-rose-400 hover:bg-rose-50 dark:hover:bg-rose-500/10 transition">
                <LogOut size={18} />
                Logout
              </button>
            </div>
          </div>
        </aside>

        {mobileOpen && <button aria-label="Close menu" className="fixed inset-0 bg-slate-900/40 z-30 lg:hidden" onClick={() => setMobileOpen(false)} />}

        {/* Main */}
        <div className="flex-1 min-w-0">
          <header className="sticky top-0 z-20 border-b border-slate-200/70 dark:border-slate-800 bg-slate-50/80 dark:bg-slate-950/80 backdrop-blur">
            <div className="px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-4">
              <div className="flex items-center gap-3">
                <button className="lg:hidden p-2 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-800" onClick={() => setMobileOpen(true)}>
                  <Menu size={20} />
                </button>
                <div>
                  <h1 className="font-semibold text-lg">{title}</h1>
                  <p className="text-xs text-slate-500 dark:text-slate-400 hidden sm:block">AI-powered skill gap analysis and career roadmap</p>
                </div>
              </div>
              <div className="flex items-center gap-2">
                <button onClick={toggleTheme} className="p-2.5 rounded-xl border border-slate-200 dark:border-slate-700 hover:bg-slate-100 dark:hover:bg-slate-800 transition" title="Toggle theme">
                  {theme === 'dark' ? <Sun size={18} /> : <Moon size={18} />}
                </button>
                <div className="hidden sm:flex items-center gap-2 px-3 py-2 rounded-xl bg-gradient-to-r from-indigo-600/10 to-violet-600/10 border border-indigo-200/60 dark:border-indigo-500/20 text-indigo-700 dark:text-indigo-300 text-sm">
                  <Sparkles size={16} />
                  <span>AI Career Coach</span>
                </div>
              </div>
            </div>
          </header>

          <main className="px-4 sm:px-6 lg:px-8 py-6">
            <Outlet />
          </main>
        </div>
      </div>
    </div>
  )
}
