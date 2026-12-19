import { useEffect, useState } from 'react'
import { BookOpen, ExternalLink, FolderKanban, Sparkles } from 'lucide-react'
import api from '../services/api'

export default function Resources() {
  const [courses, setCourses] = useState([])
  const [projects, setProjects] = useState([])
  const [role, setRole] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    const load = async () => {
      try {
        const [cRes, pRes] = await Promise.all([api.get('/courses'), api.get('/projects')])
        setCourses(cRes.data.courses || [])
        setProjects(pRes.data.projects || [])
        setRole(pRes.data.role || null)
      } catch (e) {
        setError(e?.response?.data?.error || 'Failed to load resources.')
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [])

  if (loading) return <div className="py-10 text-center text-slate-500">Loading recommendations...</div>
  if (error) return <div className="card p-6 text-rose-600">{error}</div>

  return (
    <div className="space-y-6">
      <div className="card p-6 bg-gradient-to-r from-slate-900 to-indigo-950 text-white border-0">
        <div className="flex items-start gap-3">
          <div className="h-10 w-10 rounded-xl bg-white/10 flex items-center justify-center">
            <Sparkles size={20} />
          </div>
          <div>
            <h2 className="text-xl font-bold">Learning Resources & Projects</h2>
            <p className="text-slate-300 text-sm mt-1">
              {role ? `Recommendations tailored for ${role.name}.` : 'Recommendations based on your latest analysis (or general defaults if no analysis yet).'}
              {' '}Course links are curated from trusted platforms.
            </p>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="font-semibold text-lg flex items-center gap-2"><BookOpen size={20} className="text-indigo-500" /> Recommended Courses</h3>
            <span className="text-xs text-slate-500">{courses.length} items</span>
          </div>
          {courses.length === 0 ? (
            <div className="card p-6 text-sm text-slate-500">No course recommendations yet. Run a skill gap analysis to get personalized course suggestions.</div>
          ) : (
            <div className="space-y-3">
              {courses.map((c) => (
                <div key={c.id} className="card p-4">
                  <div className="flex items-start justify-between gap-3">
                    <div>
                      <div className="flex items-center gap-2 mb-1">
                        <span className="text-xs px-2 py-0.5 rounded-full bg-indigo-50 text-indigo-700 dark:bg-indigo-500/10 dark:text-indigo-300">{c.skill_name}</span>
                        <span className="text-xs text-slate-500">{c.difficulty}</span>
                      </div>
                      <p className="font-medium">{c.title}</p>
                      <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">{c.platform} • {c.duration}</p>
                    </div>
                    <a href={c.url} target="_blank" rel="noreferrer" className="btn-secondary px-3 py-2 text-sm shrink-0">
                      Open <ExternalLink size={14} />
                    </a>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="font-semibold text-lg flex items-center gap-2"><FolderKanban size={20} className="text-violet-500" /> Suggested Projects</h3>
            <span className="text-xs text-slate-500">{projects.length} items</span>
          </div>
          {projects.length === 0 ? (
            <div className="card p-6 text-sm text-slate-500">No project recommendations available.</div>
          ) : (
            <div className="space-y-3">
              {projects.map((p) => (
                <div key={p.id} className="card p-4">
                  <div className="flex items-center gap-2 mb-1">
                    <span className="text-xs px-2 py-0.5 rounded-full bg-violet-50 text-violet-700 dark:bg-violet-500/10 dark:text-violet-300">{p.difficulty}</span>
                    <span className="text-xs text-slate-500">{p.role_name}</span>
                  </div>
                  <p className="font-medium">{p.title}</p>
                  <p className="text-sm text-slate-600 dark:text-slate-300 mt-1">{p.description}</p>
                  <div className="mt-3">
                    <p className="text-xs font-medium text-slate-500 mb-1.5">Required skills</p>
                    <div className="flex flex-wrap gap-1.5">
                      {(p.required_skills || []).map((s) => (
                        <span key={s} className="text-[11px] px-2 py-0.5 rounded-full bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300">{s}</span>
                      ))}
                    </div>
                  </div>
                  {p.learning_outcomes?.length > 0 && (
                    <p className="text-xs text-slate-500 mt-3"><span className="font-medium">Outcomes:</span> {p.learning_outcomes.join(', ')}</p>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
