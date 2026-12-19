import { useEffect, useState } from 'react'
import { UploadCloud, FileText, CheckCircle2, AlertCircle, Loader2, BadgeCheck, GraduationCap, FolderKanban, Award } from 'lucide-react'
import api from '../services/api'
import Toast from '../components/Toast'

export default function ResumeAnalyzer() {
  const [file, setFile] = useState(null)
  const [uploading, setUploading] = useState(false)
  const [analysis, setAnalysis] = useState(null)
  const [toast, setToast] = useState(null)

  const showToast = (type, message) => { setToast({ type, message }); setTimeout(() => setToast(null), 3500) }

  const loadExisting = async () => {
    try {
      const res = await api.get('/resume/analysis')
      setAnalysis(res.data.resume)
    } catch {
      // no resume yet
    }
  }

  useEffect(() => { loadExisting() }, [])

  const handleUpload = async (e) => {
    e.preventDefault()
    if (!file) return showToast('error', 'Please select a PDF or DOCX resume.')
    const ext = file.name.toLowerCase().split('.').pop()
    if (!['pdf', 'docx'].includes(ext)) return showToast('error', 'Only PDF and DOCX files are supported.')
    if (file.size > 5 * 1024 * 1024) return showToast('error', 'File size must be 5MB or less.')

    const form = new FormData()
    form.append('file', file)
    setUploading(true)
    try {
      const res = await api.post('/resume/upload', form, { headers: { 'Content-Type': 'multipart/form-data' } })
      setAnalysis(res.data.resume)
      showToast('success', 'Resume analyzed successfully.')
    } catch (err) {
      showToast('error', err?.response?.data?.error || 'Resume upload failed.')
    } finally {
      setUploading(false)
    }
  }

  return (
    <div className="space-y-6">
      <Toast toast={toast} onClose={() => setToast(null)} />
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        <div className="card p-6 xl:col-span-1">
          <h2 className="text-lg font-semibold mb-1">Upload Resume</h2>
          <p className="text-sm text-slate-500 dark:text-slate-400 mb-5">Upload a PDF or DOCX resume. We'll extract skills, education, projects, and certifications.</p>

          <form onSubmit={handleUpload} className="space-y-4">
            <label className="block">
              <div className={`border-2 border-dashed rounded-2xl p-6 text-center cursor-pointer transition ${file ? 'border-indigo-400 bg-indigo-50/50 dark:bg-indigo-500/5' : 'border-slate-300 dark:border-slate-700 hover:border-indigo-400 hover:bg-slate-50 dark:hover:bg-slate-800/50'}`}>
                <UploadCloud className="mx-auto mb-3 text-indigo-500" size={32} />
                <p className="font-medium text-sm">{file ? file.name : 'Click to choose a resume'}</p>
                <p className="text-xs text-slate-500 mt-1">PDF or DOCX, max 5MB</p>
                <input type="file" accept=".pdf,.docx" className="hidden" onChange={(e) => setFile(e.target.files?.[0] || null)} />
              </div>
            </label>
            <button type="submit" disabled={uploading || !file} className="btn-primary w-full">
              {uploading ? <><Loader2 size={16} className="animate-spin" /> Analyzing resume...</> : <><FileText size={16} /> Analyze Resume</>}
            </button>
          </form>

          <div className="mt-6 p-4 rounded-xl bg-slate-50 dark:bg-slate-800/60 text-sm">
            <p className="font-medium mb-2">What gets extracted</p>
            <ul className="space-y-1.5 text-slate-600 dark:text-slate-300">
              {['Technical & soft skills (dictionary + alias matching)', 'Education details', 'Project mentions', 'Certifications'].map((t) => (
                <li key={t} className="flex gap-2"><CheckCircle2 size={15} className="mt-0.5 text-emerald-500 shrink-0" />{t}</li>
              ))}
            </ul>
            <p className="text-xs text-slate-500 mt-3">Note: Extraction is rule-based and may miss uncommon skill names. It will not invent skills.</p>
          </div>
        </div>

        <div className="xl:col-span-2 space-y-6">
          {!analysis ? (
            <div className="card p-10 text-center text-slate-500">
              <FileText size={40} className="mx-auto mb-3 text-slate-300" />
              <p className="font-medium text-slate-700 dark:text-slate-200">No resume analyzed yet</p>
              <p className="text-sm mt-1">Upload your resume to see extracted skills and details.</p>
            </div>
          ) : (
            <>
              <div className="card p-6">
                <div className="flex flex-wrap items-start justify-between gap-3 mb-4">
                  <div>
                    <h3 className="font-semibold text-lg">Analysis Result</h3>
                    <p className="text-sm text-slate-500 dark:text-slate-400">{analysis.filename} • Uploaded {analysis.uploaded_at ? new Date(analysis.uploaded_at).toLocaleString() : ''}</p>
                  </div>
                  <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-emerald-50 text-emerald-700 dark:bg-emerald-500/10 dark:text-emerald-300 text-sm">
                    <BadgeCheck size={15} /> {analysis.skills?.length || 0} skills detected
                  </span>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
                  <div>
                    <h4 className="text-sm font-semibold mb-3 flex items-center gap-2"><span className="h-2 w-2 rounded-full bg-indigo-500" />Technical Skills</h4>
                    <div className="flex flex-wrap gap-2">
                      {(analysis.technical_skills || []).length ? analysis.technical_skills.map((s) => (
                        <span key={s.name} className="px-3 py-1 rounded-full text-xs font-medium bg-indigo-50 text-indigo-700 border border-indigo-100 dark:bg-indigo-500/10 dark:text-indigo-300 dark:border-indigo-500/20">{s.name}</span>
                      )) : <p className="text-sm text-slate-500">No technical skills detected.</p>}
                    </div>
                  </div>
                  <div>
                    <h4 className="text-sm font-semibold mb-3 flex items-center gap-2"><span className="h-2 w-2 rounded-full bg-violet-500" />Soft Skills</h4>
                    <div className="flex flex-wrap gap-2">
                      {(analysis.soft_skills || []).length ? analysis.soft_skills.map((s) => (
                        <span key={s.name} className="px-3 py-1 rounded-full text-xs font-medium bg-violet-50 text-violet-700 border border-violet-100 dark:bg-violet-500/10 dark:text-violet-300 dark:border-violet-500/20">{s.name}</span>
                      )) : <p className="text-sm text-slate-500">No soft skills detected.</p>}
                    </div>
                  </div>
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                <InfoList title="Education" icon={GraduationCap} items={analysis.education} empty="No education details detected." />
                <InfoList title="Projects" icon={FolderKanban} items={analysis.projects} empty="No project mentions detected." />
                <InfoList title="Certifications" icon={Award} items={analysis.certifications} empty="No certifications detected." />
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  )
}

function InfoList({ title, icon: Icon, items, empty }) {
  return (
    <div className="card p-5">
      <h4 className="font-semibold mb-3 flex items-center gap-2"><Icon size={16} className="text-indigo-500" />{title}</h4>
      {items && items.length ? (
        <ul className="space-y-2 text-sm text-slate-600 dark:text-slate-300">
          {items.slice(0, 8).map((item, i) => <li key={i} className="flex gap-2"><span className="mt-1.5 h-1.5 w-1.5 rounded-full bg-slate-400 shrink-0" /><span>{item}</span></li>)}
        </ul>
      ) : <p className="text-sm text-slate-500">{empty}</p>}
    </div>
  )
}
