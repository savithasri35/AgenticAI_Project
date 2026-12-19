import { useEffect, useMemo, useState } from 'react'
import { Target, Loader2, CheckCircle2, AlertTriangle, Sparkles, ArrowRight } from 'lucide-react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, Cell } from 'recharts'
import api from '../services/api'
import Toast from '../components/Toast'
import { Link } from 'react-router-dom'

export default function SkillGap() {
  const [careers, setCareers] = useState([])
  const [selectedRole, setSelectedRole] = useState('')
  const [loading, setLoading] = useState(true)
  const [analyzing, setAnalyzing] = useState(false)
  const [result, setResult] = useState(null)
  const [suggestions, setSuggestions] = useState([])
  const [toast, setToast] = useState(null)

  const showToast = (type, message) => { setToast({ type, message }); setTimeout(() => setToast(null), 3500) }

  useEffect(() => {
    const load = async () => {
      try {
        const [careersRes, latestRes] = await Promise.all([
          api.get('/careers'),
          api.get('/analysis/latest').catch(() => ({ data: { analysis: null } })),
        ])
        setCareers(careersRes.data.careers || [])
        if (latestRes.data?.analysis) {
          const a = latestRes.data.analysis
          setSelectedRole(String(a.role?.id || ''))
          setResult({
            ...a,
            matched_count: a.matched_skills?.length || 0,
            missing_count: a.missing_skills?.length || 0,
            note: 'This percentage reflects selected role skill requirements only and is not a hiring prediction.',
          })
        }
      } catch (e) {
        showToast('error', e?.response?.data?.error || 'Failed to load careers.')
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [])

  const selectedCareer = useMemo(() => careers.find(c => String(c.id) === String(selectedRole)), [careers, selectedRole])

  const runAnalysis = async () => {
    if (!selectedRole) return showToast('error', 'Please select a target career role.')
    setAnalyzing(true)
    try {
      const res = await api.post('/skill-gap/analyze', { role_id: Number(selectedRole) })
      setResult(res.data.analysis)
      setSuggestions(res.data.career_suggestions || [])
      showToast('success', 'Skill gap analysis completed.')
    } catch (e) {
      showToast('error', e?.response?.data?.error || 'Analysis failed. Make sure you uploaded a resume.')
    } finally {
      setAnalyzing(false)
    }
  }

  const chartData = result ? [
    { name: 'Matched', count: result.matched_count ?? result.matched_skills?.length ?? 0 },
    { name: 'Missing', count: result.missing_count ?? result.missing_skills?.length ?? 0 },
  ] : []

  return (
    <div className="space-y-6">
      <Toast toast={toast} onClose={() => setToast(null)} />
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        <div className="card p-6">
          <h2 className="text-lg font-semibold mb-1">Choose Target Role</h2>
          <p className="text-sm text-slate-500 dark:text-slate-400 mb-5">Select the career you want to pursue. We'll compare it with your resume skills.</p>

          {loading ? <p className="text-sm text-slate-500">Loading roles...</p> : (
            <div className="space-y-4">
              <div>
                <label className="label">Target career</label>
                <select className="input" value={selectedRole} onChange={(e) => setSelectedRole(e.target.value)}>
                  <option value="">Select a role...</option>
                  {careers.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
                </select>
              </div>

              {selectedCareer && (
                <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-800/60 border border-slate-200 dark:border-slate-700">
                  <p className="font-medium text-sm">{selectedCareer.name}</p>
                  <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">{selectedCareer.description}</p>
                  <div className="mt-3">
                    <p className="text-xs font-medium text-slate-600 dark:text-slate-300 mb-2">Required skills (sample)</p>
                    <div className="flex flex-wrap gap-1.5">
                      {selectedCareer.required_skills.slice(0, 8).map((s) => (
                        <span key={s.name} className="px-2 py-0.5 rounded-full bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 text-[11px]">{s.name}</span>
                      ))}
                    </div>
                  </div>
                </div>
              )}

              <button onClick={runAnalysis} disabled={analyzing || !selectedRole} className="btn-primary w-full">
                {analyzing ? <><Loader2 size={16} className="animate-spin" /> Analyzing...</> : <><Target size={16} /> Analyze Skill Gap</>}
              </button>
              <p className="text-xs text-slate-500">Tip: Upload your resume first on the Resume Analyzer page.</p>
            </div>
          )}
        </div>

        <div className="xl:col-span-2 space-y-6">
          {!result ? (
            <div className="card p-10 text-center text-slate-500">
              <Target size={40} className="mx-auto mb-3 text-slate-300" />
              <p className="font-medium text-slate-700 dark:text-slate-200">No analysis yet</p>
              <p className="text-sm mt-1">Select a role and run analysis to see your match percentage and missing skills.</p>
            </div>
          ) : (
            <>
              <div className="card p-6">
                <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
                  <div>
                    <p className="text-sm text-slate-500 dark:text-slate-400">Target role</p>
                    <h3 className="text-2xl font-bold">{result.role?.name}</h3>
                    <p className="text-sm text-slate-500 dark:text-slate-400 mt-2 max-w-2xl">{result.note}</p>
                  </div>
                  <div className="flex items-center gap-4">
                    <div className="relative h-24 w-24 rounded-full bg-slate-100 dark:bg-slate-800 flex items-center justify-center">
                      <div className="absolute inset-1 rounded-full bg-white dark:bg-slate-900 flex items-center justify-center border-4 border-indigo-500">
                        <span className="text-xl font-bold text-indigo-600 dark:text-indigo-400">{Math.round(result.match_percentage)}%</span>
                      </div>
                    </div>
                    <div className="text-sm">
                      <div className="font-medium">Skill Match</div>
                      <div className="text-slate-500 dark:text-slate-400">{result.matched_count ?? result.matched_skills?.length} matched / {(result.matched_count ?? 0) + (result.missing_count ?? 0)} required+preferred</div>
                    </div>
                  </div>
                </div>

                <div className="mt-6 h-56">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={chartData} layout="vertical" margin={{ left: 20, right: 20 }}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#94a3b833" />
                      <XAxis type="number" allowDecimals={false} />
                      <YAxis type="category" dataKey="name" tick={{ fontSize: 12 }} />
                      <Tooltip />
                      <Bar dataKey="count" radius={[0, 8, 8, 0]}>
                        {chartData.map((entry, i) => <Cell key={i} fill={entry.name === 'Matched' ? '#6366f1' : '#f59e0b'} />)}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div className="card p-5">
                  <h4 className="font-semibold mb-3 flex items-center gap-2 text-emerald-700 dark:text-emerald-400"><CheckCircle2 size={18} /> Existing Skills</h4>
                  <div className="space-y-2">
                    {(result.matched_skills || []).length ? result.matched_skills.map((s) => (
                      <div key={s.name} className="flex items-center justify-between gap-3 p-2.5 rounded-lg bg-emerald-50/70 dark:bg-emerald-500/5 border border-emerald-100 dark:border-emerald-500/10">
                        <div>
                          <p className="text-sm font-medium">{s.name}</p>
                          <p className="text-xs text-slate-500">{s.required ? 'Required' : 'Preferred'} • weight {s.importance_weight}</p>
                        </div>
                        <span className="text-xs text-emerald-700 dark:text-emerald-400">Matched</span>
                      </div>
                    )) : <p className="text-sm text-slate-500">No matching skills found for this role yet.</p>}
                  </div>
                </div>
                <div className="card p-5">
                  <h4 className="font-semibold mb-3 flex items-center gap-2 text-amber-700 dark:text-amber-400"><AlertTriangle size={18} /> Missing Skills</h4>
                  <div className="space-y-2">
                    {(result.missing_skills || []).length ? result.missing_skills.map((s) => (
                      <div key={s.name} className="flex items-center justify-between gap-3 p-2.5 rounded-lg bg-amber-50/70 dark:bg-amber-500/5 border border-amber-100 dark:border-amber-500/10">
                        <div>
                          <p className="text-sm font-medium">{s.name}</p>
                          <p className="text-xs text-slate-500">{s.required ? 'Required' : 'Preferred'} • weight {s.importance_weight}</p>
                        </div>
                        <span className="text-xs text-amber-700 dark:text-amber-400">To learn</span>
                      </div>
                    )) : <p className="text-sm text-slate-500">No missing skills. Great match!</p>}
                  </div>
                </div>
              </div>

              <div className="card p-5">
                <div className="flex items-center justify-between gap-3 mb-4">
                  <div>
                    <h4 className="font-semibold flex items-center gap-2"><Sparkles size={18} className="text-indigo-500" /> AI Career Recommendations</h4>
                    <p className="text-sm text-slate-500 dark:text-slate-400">Based on your current resume skills (explainable matching, not a hiring prediction).</p>
                  </div>
                  <Link to="/roadmap" className="text-sm text-indigo-600 dark:text-indigo-400 hover:underline inline-flex items-center gap-1">View roadmap <ArrowRight size={14} /></Link>
                </div>
                {suggestions.length ? (
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                    {suggestions.map((s) => (
                      <div key={s.role_id} className="p-4 rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50/60 dark:bg-slate-800/40">
                        <div className="flex items-center justify-between gap-2">
                          <p className="font-medium">{s.role_name}</p>
                          <span className="text-sm font-semibold text-indigo-600 dark:text-indigo-400">{s.match_percentage}%</span>
                        </div>
                        <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">{s.reason}</p>
                        {s.missing_skills?.length > 0 && <p className="text-xs mt-2 text-slate-600 dark:text-slate-300"><span className="font-medium">Missing:</span> {s.missing_skills.join(', ')}</p>}
                      </div>
                    ))}
                  </div>
                ) : <p className="text-sm text-slate-500">Run an analysis to see recommendations.</p>}
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  )
}
