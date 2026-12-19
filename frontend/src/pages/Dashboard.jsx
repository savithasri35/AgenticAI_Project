import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { FileText, Target, TrendingUp, CheckCircle2, ArrowRight, BookOpen, Upload, Sparkles } from 'lucide-react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, PieChart, Pie, Cell, CartesianGrid } from 'recharts'
import api from '../services/api'
import { useAuth } from '../context/AuthContext'

const COLORS = ['#6366f1', '#8b5cf6', '#22c55e', '#f59e0b', '#ef4444', '#06b6d4']

function StatCard({ icon: Icon, label, value, sub, color = 'indigo' }) {
  const colorMap = {
    indigo: 'from-indigo-500/15 to-indigo-500/5 text-indigo-600 dark:text-indigo-400',
    violet: 'from-violet-500/15 to-violet-500/5 text-violet-600 dark:text-violet-400',
    emerald: 'from-emerald-500/15 to-emerald-500/5 text-emerald-600 dark:text-emerald-400',
    amber: 'from-amber-500/15 to-amber-500/5 text-amber-600 dark:text-amber-400',
  }
  return (
    <div className="card p-5">
      <div className="flex items-start justify-between gap-4">
        <div>
          <p className="text-sm text-slate-500 dark:text-slate-400">{label}</p>
          <p className="text-2xl font-bold mt-1">{value}</p>
          {sub && <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">{sub}</p>}
        </div>
        <div className={`h-10 w-10 rounded-xl bg-gradient-to-br ${colorMap[color]} flex items-center justify-center`}>
          <Icon size={20} />
        </div>
      </div>
    </div>
  )
}

export default function Dashboard() {
  const { user } = useAuth()
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    const load = async () => {
      try {
        const res = await api.get('/dashboard')
        setData(res.data)
      } catch (e) {
        setError(e?.response?.data?.error || 'Failed to load dashboard.')
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [])

  if (loading) return <div className="py-10 text-center text-slate-500">Loading dashboard...</div>
  if (error) return <div className="card p-6 text-rose-600">{error}</div>

  const profile = data?.profile || {}
  const resume = data?.resume
  const analysis = data?.analysis
  const progress = data?.roadmap_progress || { percentage: 0, completed_tasks: 0, total_tasks: 0 }
  const history = data?.history || []

  const gapChartData = analysis ? [
    { name: 'Matched', value: analysis.matched_count || 0 },
    { name: 'Missing', value: analysis.missing_count || 0 },
  ] : []

  const historyChart = [...history].reverse().map((h) => ({
    name: (h.role_name || 'Role').split(' ').slice(0, 2).join(' '),
    match: h.match_percentage,
  }))

  return (
    <div className="space-y-6">
      <div className="card p-6 bg-gradient-to-r from-indigo-600 to-violet-600 text-white border-0">
        <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
          <div>
            <p className="text-indigo-100 text-sm mb-1">Welcome back</p>
            <h2 className="text-2xl sm:text-3xl font-bold">{profile.full_name || user?.full_name || 'Student'} 👋</h2>
            <p className="text-indigo-100 mt-2 max-w-2xl">
              {analysis
                ? `You're ${analysis.match_percentage}% aligned with ${analysis.role_name}. Keep going on your roadmap to close the remaining skill gaps.`
                : 'Upload your resume and choose a target career to get your personalized skill gap analysis and learning roadmap.'}
            </p>
          </div>
          <div className="flex gap-3">
            <Link to="/resume" className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-white text-indigo-700 font-semibold hover:bg-indigo-50 transition">
              <Upload size={16} /> Upload Resume
            </Link>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <StatCard icon={FileText} label="Detected Skills" value={resume?.skill_count ?? 0} sub={resume ? `${resume.technical_count} technical, ${resume.soft_count} soft` : 'No resume uploaded yet'} color="indigo" />
        <StatCard icon={Target} label="Skill Match" value={analysis ? `${analysis.match_percentage}%` : '—'} sub={analysis?.role_name || 'Run analysis to see match'} color="violet" />
        <StatCard icon={TrendingUp} label="Missing Skills" value={analysis?.missing_count ?? '—'} sub={analysis ? 'Skills to focus on' : 'Select a target role'} color="amber" />
        <StatCard icon={CheckCircle2} label="Roadmap Progress" value={`${progress.percentage}%`} sub={`${progress.completed_tasks}/${progress.total_tasks} tasks completed`} color="emerald" />
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        <div className="card p-5 xl:col-span-2">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="font-semibold">Analysis History</h3>
              <p className="text-sm text-slate-500 dark:text-slate-400">Recent skill match results</p>
            </div>
            <Link to="/skill-gap" className="text-sm text-indigo-600 dark:text-indigo-400 hover:underline inline-flex items-center gap-1">Analyze <ArrowRight size={14} /></Link>
          </div>
          {historyChart.length > 0 ? (
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={historyChart} margin={{ top: 10, right: 10, left: -10, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#94a3b833" />
                  <XAxis dataKey="name" tick={{ fontSize: 12 }} />
                  <YAxis domain={[0, 100]} tick={{ fontSize: 12 }} />
                  <Tooltip />
                  <Bar dataKey="match" fill="#6366f1" radius={[8, 8, 0, 0]} name="Match %" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <div className="h-72 flex flex-col items-center justify-center text-center text-slate-500">
              <Target size={36} className="mb-3 text-slate-300" />
              <p className="font-medium">No analysis history yet</p>
              <p className="text-sm mt-1">Run a skill gap analysis to see your progress over time.</p>
            </div>
          )}
        </div>

        <div className="card p-5">
          <h3 className="font-semibold mb-1">Skill Gap Snapshot</h3>
          <p className="text-sm text-slate-500 dark:text-slate-400 mb-4">Matched vs missing for target role</p>
          {analysis ? (
            <>
              <div className="h-56">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie data={gapChartData} dataKey="value" nameKey="name" innerRadius={55} outerRadius={80} paddingAngle={4}>
                      {gapChartData.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
              </div>
              <div className="space-y-2 text-sm">
                <div className="flex justify-between"><span className="flex items-center gap-2"><span className="h-2.5 w-2.5 rounded-full bg-indigo-500" />Matched</span><span className="font-medium">{analysis.matched_count}</span></div>
                <div className="flex justify-between"><span className="flex items-center gap-2"><span className="h-2.5 w-2.5 rounded-full bg-violet-500" />Missing</span><span className="font-medium">{analysis.missing_count}</span></div>
              </div>
            </>
          ) : (
            <div className="h-56 flex flex-col items-center justify-center text-center text-slate-500">
              <Sparkles size={32} className="mb-3 text-slate-300" />
              <p className="text-sm">Analyze a role to see your gap breakdown.</p>
            </div>
          )}
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card p-5">
          <div className="flex items-center justify-between mb-4">
            <h3 className="font-semibold">Student Profile</h3>
            <Link to="/profile" className="text-sm text-indigo-600 dark:text-indigo-400 hover:underline">Edit</Link>
          </div>
          <div className="grid grid-cols-2 gap-4 text-sm">
            <div><p className="text-slate-500 dark:text-slate-400">Name</p><p className="font-medium mt-0.5">{profile.full_name || '—'}</p></div>
            <div><p className="text-slate-500 dark:text-slate-400">Email</p><p className="font-medium mt-0.5 break-all">{profile.email || '—'}</p></div>
            <div><p className="text-slate-500 dark:text-slate-400">College</p><p className="font-medium mt-0.5">{profile.college_name || '—'}</p></div>
            <div><p className="text-slate-500 dark:text-slate-400">Department</p><p className="font-medium mt-0.5">{profile.department || '—'}</p></div>
            <div><p className="text-slate-500 dark:text-slate-400">Target Role</p><p className="font-medium mt-0.5">{profile.target_role?.name || analysis?.role_name || 'Not selected'}</p></div>
            <div><p className="text-slate-500 dark:text-slate-400">Graduation Year</p><p className="font-medium mt-0.5">{profile.graduation_year || '—'}</p></div>
          </div>
        </div>

        <div className="card p-5">
          <div className="flex items-center justify-between mb-4">
            <h3 className="font-semibold">Next Actions</h3>
            <span className="text-xs px-2 py-1 rounded-full bg-indigo-50 text-indigo-700 dark:bg-indigo-500/10 dark:text-indigo-300">Recommended</span>
          </div>
          <div className="space-y-3">
            {!resume && <ActionRow to="/resume" icon={Upload} title="Upload your resume" desc="Extract skills and education automatically." />}
            {resume && !analysis && <ActionRow to="/skill-gap" icon={Target} title="Run skill gap analysis" desc="Compare your skills with a target role." />}
            {analysis && <ActionRow to="/roadmap" icon={TrendingUp} title="Follow your roadmap" desc="Complete weekly tasks and track progress." />}
            <ActionRow to="/resources" icon={BookOpen} title="Explore courses & projects" desc="Learn missing skills with curated resources." />
            <ActionRow to="/quiz" icon={CheckCircle2} title="Take a skill quiz" desc="Self-assess your understanding." />
          </div>
        </div>
      </div>
    </div>
  )
}

function ActionRow({ to, icon: Icon, title, desc }) {
  return (
    <Link to={to} className="flex items-center gap-3 p-3 rounded-xl hover:bg-slate-50 dark:hover:bg-slate-800/70 transition border border-transparent hover:border-slate-200 dark:hover:border-slate-700">
      <div className="h-9 w-9 rounded-lg bg-indigo-50 dark:bg-indigo-500/10 text-indigo-600 dark:text-indigo-400 flex items-center justify-center">
        <Icon size={18} />
      </div>
      <div className="flex-1 min-w-0">
        <p className="text-sm font-medium">{title}</p>
        <p className="text-xs text-slate-500 dark:text-slate-400">{desc}</p>
      </div>
      <ArrowRight size={16} className="text-slate-400" />
    </Link>
  )
}
