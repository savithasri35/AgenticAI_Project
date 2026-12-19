import { useEffect, useState } from 'react'
import { Save, Loader2, Download } from 'lucide-react'
import api from '../services/api'
import Toast from '../components/Toast'
import { useAuth } from '../context/AuthContext'

export default function Profile() {
  const { refreshProfile } = useAuth()
  const [form, setForm] = useState({
    full_name: '', email: '', college_name: '', department: '', graduation_year: '', career_interests: '', target_role_id: ''
  })
  const [careers, setCareers] = useState([])
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [downloading, setDownloading] = useState(false)
  const [toast, setToast] = useState(null)

  const showToast = (type, message) => { setToast({ type, message }); setTimeout(() => setToast(null), 3000) }

  useEffect(() => {
    const load = async () => {
      try {
        const [pRes, cRes] = await Promise.all([api.get('/profile'), api.get('/careers')])
        const p = pRes.data
        setForm({
          full_name: p.full_name || '',
          email: p.email || '',
          college_name: p.college_name || '',
          department: p.department || '',
          graduation_year: p.graduation_year || '',
          career_interests: p.career_interests || '',
          target_role_id: p.target_role?.id || '',
        })
        setCareers(cRes.data.careers || [])
      } catch (e) {
        showToast('error', e?.response?.data?.error || 'Failed to load profile.')
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [])

  const onChange = (e) => setForm({ ...form, [e.target.name]: e.target.value })

  const save = async (e) => {
    e.preventDefault()
    setSaving(true)
    try {
      await api.put('/profile', {
        full_name: form.full_name,
        college_name: form.college_name,
        department: form.department,
        graduation_year: form.graduation_year ? Number(form.graduation_year) : null,
        career_interests: form.career_interests,
        target_role_id: form.target_role_id ? Number(form.target_role_id) : null,
      })
      await refreshProfile()
      showToast('success', 'Profile updated successfully.')
    } catch (e) {
      showToast('error', e?.response?.data?.error || 'Failed to update profile.')
    } finally {
      setSaving(false)
    }
  }

  const downloadReport = async () => {
    setDownloading(true)
    try {
      const res = await api.get('/report/download', { responseType: 'blob' })
      const url = window.URL.createObjectURL(new Blob([res.data], { type: 'application/pdf' }))
      const a = document.createElement('a')
      a.href = url
      a.download = 'SkillBridge_AI_Report.pdf'
      document.body.appendChild(a)
      a.click()
      a.remove()
      window.URL.revokeObjectURL(url)
    } catch (e) {
      // when blob error, try to parse
      showToast('error', 'Could not download report. Run a skill gap analysis first.')
    } finally {
      setDownloading(false)
    }
  }

  if (loading) return <div className="py-10 text-center text-slate-500">Loading profile...</div>

  return (
    <div className="space-y-6 max-w-4xl">
      <Toast toast={toast} onClose={() => setToast(null)} />
      <div className="card p-6">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 mb-6">
          <div>
            <h2 className="text-xl font-semibold">Profile Settings</h2>
            <p className="text-sm text-slate-500 dark:text-slate-400">Manage your student details and target career.</p>
          </div>
          <button onClick={downloadReport} disabled={downloading} className="btn-secondary">
            {downloading ? <Loader2 size={16} className="animate-spin" /> : <Download size={16} />}
            Download Report
          </button>
        </div>

        <form onSubmit={save} className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="label">Full name</label>
            <input name="full_name" className="input" value={form.full_name} onChange={onChange} required />
          </div>
          <div>
            <label className="label">Email</label>
            <input className="input bg-slate-50 dark:bg-slate-800/50" value={form.email} disabled />
          </div>
          <div>
            <label className="label">College name</label>
            <input name="college_name" className="input" value={form.college_name} onChange={onChange} />
          </div>
          <div>
            <label className="label">Department</label>
            <input name="department" className="input" value={form.department} onChange={onChange} />
          </div>
          <div>
            <label className="label">Graduation year</label>
            <input name="graduation_year" type="number" className="input" value={form.graduation_year} onChange={onChange} placeholder="2026" />
          </div>
          <div>
            <label className="label">Target career role</label>
            <select name="target_role_id" className="input" value={form.target_role_id} onChange={onChange}>
              <option value="">Select a role</option>
              {careers.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
            </select>
          </div>
          <div className="md:col-span-2">
            <label className="label">Career interests</label>
            <textarea name="career_interests" className="input min-h-[100px]" value={form.career_interests} onChange={onChange} placeholder="e.g. Backend development, AI, cloud..." />
          </div>
          <div className="md:col-span-2 flex justify-end">
            <button type="submit" disabled={saving} className="btn-primary">
              {saving ? <><Loader2 size={16} className="animate-spin" /> Saving...</> : <><Save size={16} /> Save Profile</>}
            </button>
          </div>
        </form>
      </div>

      <div className="card p-5 text-sm text-slate-600 dark:text-slate-300">
        <p className="font-medium text-slate-900 dark:text-slate-100 mb-1">Privacy & report note</p>
        <p>Your resume is stored locally for analysis in this demo setup. The generated report summarizes your detected skills and role match. The match percentage reflects selected role skill requirements only and is not a hiring guarantee.</p>
      </div>
    </div>
  )
}
