import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { BrainCircuit, Mail, Lock, User, School, BookOpen, Calendar, Target, ArrowRight, Sparkles } from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import Toast from '../components/Toast'

export default function AuthPage() {
  const [mode, setMode] = useState('login')
  const [loading, setLoading] = useState(false)
  const [toast, setToast] = useState(null)
  const { login, register } = useAuth()
  const navigate = useNavigate()
  const [form, setForm] = useState({
    full_name: '', email: '', password: '', college_name: '', department: '', graduation_year: '', career_interests: ''
  })

  const showToast = (type, message) => {
    setToast({ type, message })
    setTimeout(() => setToast(null), 3500)
  }

  const onChange = (e) => setForm({ ...form, [e.target.name]: e.target.value })

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    try {
      if (mode === 'login') {
        await login(form.email, form.password)
        navigate('/')
      } else {
        if (!form.full_name.trim()) return showToast('error', 'Full name is required.')
        if (form.password.length < 6) return showToast('error', 'Password must be at least 6 characters.')
        await register({
          ...form,
          graduation_year: form.graduation_year ? Number(form.graduation_year) : null,
        })
        showToast('success', 'Account created successfully!')
        navigate('/')
      }
    } catch (err) {
      showToast('error', err?.response?.data?.error || 'Something went wrong. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-slate-950 text-white flex">
      <Toast toast={toast} onClose={() => setToast(null)} />
      {/* Left panel */}
      <div className="hidden lg:flex lg:w-1/2 relative overflow-hidden p-12 flex-col justify-between bg-gradient-to-br from-slate-950 via-indigo-950 to-slate-900 border-r border-white/10">
        <div className="absolute inset-0 opacity-30" style={{backgroundImage:'radial-gradient(circle at 20% 20%, #6366f1 0, transparent 35%), radial-gradient(circle at 80% 30%, #8b5cf6 0, transparent 30%), radial-gradient(circle at 50% 80%, #2563eb 0, transparent 35%)'}} />
        <div className="relative">
          <div className="flex items-center gap-3 mb-10">
            <div className="h-12 w-12 rounded-2xl bg-gradient-to-br from-indigo-500 to-violet-500 flex items-center justify-center shadow-glow">
              <BrainCircuit size={26} />
            </div>
            <div>
              <div className="text-2xl font-bold">SkillBridge AI</div>
              <div className="text-sm text-indigo-200/80">Student Skill Gap Analyzer</div>
            </div>
          </div>
          <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-white/10 border border-white/10 text-indigo-200 text-sm mb-6">
            <Sparkles size={14} /> AI-powered career readiness
          </div>
          <h1 className="text-4xl xl:text-5xl font-bold leading-tight mb-5">
            Turn your resume into a
            <span className="text-transparent bg-clip-text bg-gradient-to-r from-indigo-400 to-violet-400"> clear career plan.</span>
          </h1>
          <p className="text-slate-300 text-lg max-w-xl">
            Upload your resume, discover skill gaps for your dream role, and get a personalized roadmap with courses and projects.
          </p>
        </div>
        <div className="relative grid grid-cols-2 gap-4">
          {[
            ['Resume Skill Extraction', 'Detect technical and soft skills from your resume.'],
            ['Role Gap Analysis', 'See exactly what your target job requires.'],
            ['Personalized Roadmap', 'Get a week-by-week learning plan.'],
            ['Progress Tracking', 'Track learning and quiz progress in one place.'],
          ].map(([t, d]) => (
            <div key={t} className="rounded-2xl bg-white/5 border border-white/10 p-4">
              <div className="font-semibold text-sm mb-1">{t}</div>
              <div className="text-xs text-slate-300">{d}</div>
            </div>
          ))}
        </div>
      </div>

      {/* Right panel */}
      <div className="flex-1 flex items-center justify-center p-6 sm:p-10 bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-100">
        <div className="w-full max-w-md">
          <div className="lg:hidden flex items-center gap-3 mb-8">
            <div className="h-10 w-10 rounded-xl bg-gradient-to-br from-indigo-600 to-violet-600 flex items-center justify-center text-white">
              <BrainCircuit size={22} />
            </div>
            <div className="font-bold text-xl">SkillBridge AI</div>
          </div>

          <div className="card p-6 sm:p-8">
            <div className="flex gap-2 p-1 bg-slate-100 dark:bg-slate-800 rounded-xl mb-6">
              {['login', 'register'].map((m) => (
                <button key={m} onClick={() => setMode(m)} className={`flex-1 py-2 rounded-lg text-sm font-medium transition ${mode === m ? 'bg-white dark:bg-slate-700 shadow-sm text-slate-900 dark:text-white' : 'text-slate-500'}`}>
                  {m === 'login' ? 'Log in' : 'Create account'}
                </button>
              ))}
            </div>

            <h2 className="text-2xl font-bold mb-1">{mode === 'login' ? 'Welcome back' : 'Create your account'}</h2>
            <p className="text-sm text-slate-500 dark:text-slate-400 mb-6">
              {mode === 'login' ? 'Log in to continue your career readiness journey.' : 'Start analyzing your skills and building your roadmap.'}
            </p>

            <form onSubmit={handleSubmit} className="space-y-4">
              {mode === 'register' && (
                <div>
                  <label className="label">Full name</label>
                  <div className="relative">
                    <User size={16} className="absolute left-3 top-3 text-slate-400" />
                    <input name="full_name" value={form.full_name} onChange={onChange} className="input pl-9" placeholder="Your full name" />
                  </div>
                </div>
              )}
              <div>
                <label className="label">Email</label>
                <div className="relative">
                  <Mail size={16} className="absolute left-3 top-3 text-slate-400" />
                  <input name="email" type="email" value={form.email} onChange={onChange} className="input pl-9" placeholder="you@example.com" required />
                </div>
              </div>
              <div>
                <label className="label">Password</label>
                <div className="relative">
                  <Lock size={16} className="absolute left-3 top-3 text-slate-400" />
                  <input name="password" type="password" value={form.password} onChange={onChange} className="input pl-9" placeholder={mode === 'login' ? 'Enter password' : 'At least 6 characters'} required />
                </div>
              </div>

              {mode === 'register' && (
                <>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                    <div>
                      <label className="label">College</label>
                      <div className="relative">
                        <School size={16} className="absolute left-3 top-3 text-slate-400" />
                        <input name="college_name" value={form.college_name} onChange={onChange} className="input pl-9" placeholder="College name" />
                      </div>
                    </div>
                    <div>
                      <label className="label">Department</label>
                      <div className="relative">
                        <BookOpen size={16} className="absolute left-3 top-3 text-slate-400" />
                        <input name="department" value={form.department} onChange={onChange} className="input pl-9" placeholder="e.g. CSE" />
                      </div>
                    </div>
                  </div>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                    <div>
                      <label className="label">Graduation year</label>
                      <div className="relative">
                        <Calendar size={16} className="absolute left-3 top-3 text-slate-400" />
                        <input name="graduation_year" type="number" value={form.graduation_year} onChange={onChange} className="input pl-9" placeholder="2026" />
                      </div>
                    </div>
                    <div>
                      <label className="label">Career interest</label>
                      <div className="relative">
                        <Target size={16} className="absolute left-3 top-3 text-slate-400" />
                        <input name="career_interests" value={form.career_interests} onChange={onChange} className="input pl-9" placeholder="e.g. Data Science" />
                      </div>
                    </div>
                  </div>
                </>
              )}

              <button type="submit" disabled={loading} className="btn-primary w-full mt-2">
                {loading ? 'Please wait...' : (mode === 'login' ? 'Log in' : 'Create account')}
                {!loading && <ArrowRight size={16} />}
              </button>
            </form>
          </div>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-4 text-center">
            Demo-ready local app. No paid API keys required.
          </p>
        </div>
      </div>
    </div>
  )
}
