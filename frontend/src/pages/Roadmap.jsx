import { useEffect, useState } from 'react'
import { CheckCircle2, Circle, Clock, BookOpen, Target, Loader2 } from 'lucide-react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts'
import api from '../services/api'
import Toast from '../components/Toast'

export default function Roadmap() {
  const [roadmap, setRoadmap] = useState(null)
  const [loading, setLoading] = useState(true)
  const [updatingId, setUpdatingId] = useState(null)
  const [toast, setToast] = useState(null)

  const showToast = (type, message) => { setToast({ type, message }); setTimeout(() => setToast(null), 3000) }

  const load = async () => {
    setLoading(true)
    try {
      const res = await api.get('/roadmap')
      setRoadmap(res.data.roadmap)
    } catch (e) {
      showToast('error', e?.response?.data?.error || 'Failed to load roadmap.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [])

  const toggleTask = async (task) => {
    const nextStatus = task.status === 'completed' ? 'pending' : 'completed'
    setUpdatingId(task.id)
    try {
      const res = await api.put('/roadmap/progress', { task_id: task.id, status: nextStatus })
      setRoadmap((prev) => {
        if (!prev) return prev
        const tasks = prev.tasks.map((t) => t.id === task.id ? { ...t, status: nextStatus } : t)
        return { ...prev, tasks, progress: res.data.progress }
      })
    } catch (e) {
      showToast('error', e?.response?.data?.error || 'Failed to update progress.')
    } finally {
      setUpdatingId(null)
    }
  }

  if (loading) return <div className="py-10 text-center text-slate-500">Loading roadmap...</div>

  if (!roadmap) {
    return (
      <div className="card p-10 text-center text-slate-500">
        <Target size={40} className="mx-auto mb-3 text-slate-300" />
        <p className="font-medium text-slate-700 dark:text-slate-200">No roadmap yet</p>
        <p className="text-sm mt-1">Run a skill gap analysis first. Your personalized roadmap will be generated from your missing skills.</p>
      </div>
    )
  }

  const progress = roadmap.progress || { percentage: 0, completed_tasks: 0, total_tasks: 0 }
  const chartData = roadmap.tasks.map((t) => ({
    name: t.skill_name.length > 12 ? t.skill_name.slice(0, 12) + '…' : t.skill_name,
    hours: t.estimated_hours || 0,
    done: t.status === 'completed' ? 1 : 0,
  }))

  return (
    <div className="space-y-6">
      <Toast toast={toast} onClose={() => setToast(null)} />
      <div className="card p-6">
        <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
          <div>
            <p className="text-sm text-slate-500 dark:text-slate-400">Personalized learning plan</p>
            <h2 className="text-2xl font-bold">{roadmap.title}</h2>
            <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">Target role: {roadmap.role_name || 'Selected role'} • {progress.total_tasks} tasks</p>
          </div>
          <div className="min-w-[260px]">
            <div className="flex justify-between text-sm mb-2">
              <span className="text-slate-600 dark:text-slate-300">Overall progress</span>
              <span className="font-semibold text-indigo-600 dark:text-indigo-400">{progress.percentage}%</span>
            </div>
            <div className="h-3 rounded-full bg-slate-200 dark:bg-slate-800 overflow-hidden">
              <div className="h-full rounded-full bg-gradient-to-r from-indigo-600 to-violet-600 transition-all" style={{ width: `${progress.percentage}%` }} />
            </div>
            <p className="text-xs text-slate-500 mt-2">{progress.completed_tasks} of {progress.total_tasks} tasks completed</p>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        <div className="xl:col-span-2 space-y-4">
          {roadmap.tasks.map((task) => (
            <div key={task.id} className={`card p-5 border ${task.status === 'completed' ? 'border-emerald-200 dark:border-emerald-500/20' : 'border-slate-200/70 dark:border-slate-800'}`}>
              <div className="flex items-start gap-4">
                <button
                  onClick={() => toggleTask(task)}
                  disabled={updatingId === task.id}
                  className={`mt-0.5 shrink-0 rounded-full ${task.status === 'completed' ? 'text-emerald-500' : 'text-slate-300 hover:text-indigo-500'} disabled:opacity-50`}
                  title="Toggle completion"
                >
                  {updatingId === task.id ? <Loader2 size={22} className="animate-spin" /> : task.status === 'completed' ? <CheckCircle2 size={22} /> : <Circle size={22} />}
                </button>
                <div className="flex-1 min-w-0">
                  <div className="flex flex-wrap items-center gap-2 mb-1">
                    <h3 className={`font-semibold ${task.status === 'completed' ? 'line-through text-slate-400' : ''}`}>{task.skill_name}</h3>
                    <span className="text-xs px-2 py-0.5 rounded-full bg-indigo-50 text-indigo-700 dark:bg-indigo-500/10 dark:text-indigo-300">Week {task.week_start}{task.week_end !== task.week_start ? `-${task.week_end}` : ''}</span>
                    <span className="text-xs px-2 py-0.5 rounded-full bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-300 inline-flex items-center gap-1"><Clock size={12} /> {task.estimated_hours} hrs</span>
                  </div>
                  <p className="text-sm text-slate-600 dark:text-slate-300 mb-3">{task.mini_project}</p>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
                    <div>
                      <p className="font-medium mb-1.5">Learning objectives</p>
                      <ul className="space-y-1 text-slate-600 dark:text-slate-300">
                        {(task.objectives || []).map((o, i) => <li key={i} className="flex gap-2"><span className="mt-1.5 h-1.5 w-1.5 rounded-full bg-indigo-400 shrink-0" />{o}</li>)}
                      </ul>
                    </div>
                    <div>
                      <p className="font-medium mb-1.5">Practice exercises</p>
                      <ul className="space-y-1 text-slate-600 dark:text-slate-300">
                        {(task.exercises || []).map((o, i) => <li key={i} className="flex gap-2"><span className="mt-1.5 h-1.5 w-1.5 rounded-full bg-violet-400 shrink-0" />{o}</li>)}
                      </ul>
                    </div>
                  </div>
                  {task.resources?.length > 0 && (
                    <div className="mt-3 pt-3 border-t border-slate-100 dark:border-slate-800">
                      <p className="text-xs font-medium text-slate-500 mb-2 flex items-center gap-1"><BookOpen size={13} /> Resources</p>
                      <div className="flex flex-wrap gap-2">
                        {task.resources.map((r, i) => (
                          <a key={i} href={r.url} target="_blank" rel="noreferrer" className="text-xs px-2.5 py-1.5 rounded-lg bg-slate-100 dark:bg-slate-800 hover:bg-indigo-50 dark:hover:bg-indigo-500/10 text-slate-700 dark:text-slate-300 hover:text-indigo-700">
                            {r.platform}: {r.title}
                          </a>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>

        <div className="space-y-6">
          <div className="card p-5">
            <h3 className="font-semibold mb-1">Estimated Effort</h3>
            <p className="text-sm text-slate-500 dark:text-slate-400 mb-4">Planned hours per roadmap item</p>
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chartData} margin={{ left: -10, right: 10 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#94a3b833" />
                  <XAxis dataKey="name" tick={{ fontSize: 10 }} interval={0} angle={-20} height={50} />
                  <YAxis tick={{ fontSize: 12 }} />
                  <Tooltip />
                  <Bar dataKey="hours" fill="#8b5cf6" radius={[6,6,0,0]} name="Hours" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
          <div className="card p-5">
            <h3 className="font-semibold mb-3">How to use this roadmap</h3>
            <ul className="space-y-2 text-sm text-slate-600 dark:text-slate-300">
              <li className="flex gap-2"><span className="text-indigo-500 font-bold">1.</span>Follow tasks in order (dependencies come first).</li>
              <li className="flex gap-2"><span className="text-indigo-500 font-bold">2.</span>Use the linked resources and complete exercises.</li>
              <li className="flex gap-2"><span className="text-indigo-500 font-bold">3.</span>Mark tasks complete to track your progress.</li>
              <li className="flex gap-2"><span className="text-indigo-500 font-bold">4.</span>Finish with the capstone project to consolidate skills.</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  )
}
