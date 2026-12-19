import { useEffect, useState } from 'react'
import { GraduationCap, Loader2, CheckCircle2, XCircle, History } from 'lucide-react'
import api from '../services/api'
import Toast from '../components/Toast'

export default function Quiz() {
  const [skill, setSkill] = useState('')
  const [difficulty, setDifficulty] = useState('Beginner')
  const [questions, setQuestions] = useState([])
  const [answers, setAnswers] = useState({})
  const [loading, setLoading] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [result, setResult] = useState(null)
  const [history, setHistory] = useState([])
  const [toast, setToast] = useState(null)

  const showToast = (type, message) => { setToast({ type, message }); setTimeout(() => setToast(null), 3000) }

  const loadHistory = async () => {
    try {
      const res = await api.get('/quiz/history')
      setHistory(res.data.history || [])
    } catch { /* ignore */ }
  }

  useEffect(() => { loadHistory() }, [])

  const startQuiz = async () => {
    setLoading(true)
    setResult(null)
    setAnswers({})
    try {
      const res = await api.get('/quiz/questions', { params: { skill: skill || undefined, difficulty, limit: 10 } })
      setQuestions(res.data.questions || [])
      if ((res.data.questions || []).length === 0) showToast('error', 'No questions found for that skill. Try another skill or leave blank.')
      if (!skill && res.data.skill) setSkill(res.data.skill === 'General' ? '' : res.data.skill)
    } catch (e) {
      showToast('error', e?.response?.data?.error || 'Failed to load quiz.')
    } finally {
      setLoading(false)
    }
  }

  const submit = async () => {
    if (questions.length === 0) return
    const payload = questions.map((q) => ({ question_id: q.id, selected_option: answers[q.id] }))
    if (payload.some((a) => a.selected_option === undefined)) {
      return showToast('error', 'Please answer all questions before submitting.')
    }
    setSubmitting(true)
    try {
      const res = await api.post('/quiz/submit', { answers: payload })
      setResult(res.data)
      loadHistory()
      window.scrollTo({ top: 0, behavior: 'smooth' })
    } catch (e) {
      showToast('error', e?.response?.data?.error || 'Failed to submit quiz.')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="space-y-6">
      <Toast toast={toast} onClose={() => setToast(null)} />
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        <div className="card p-6">
          <h2 className="text-lg font-semibold mb-1">Skill Assessment Quiz</h2>
          <p className="text-sm text-slate-500 dark:text-slate-400 mb-5">Test your understanding with a quick multiple-choice quiz. Results are for self-assessment only.</p>
          <div className="space-y-4">
            <div>
              <label className="label">Skill (optional)</label>
              <input className="input" value={skill} onChange={(e) => setSkill(e.target.value)} placeholder="e.g. Python, SQL, React" />
              <p className="text-xs text-slate-500 mt-1">Leave blank to use a missing skill from your latest analysis.</p>
            </div>
            <div>
              <label className="label">Difficulty</label>
              <select className="input" value={difficulty} onChange={(e) => setDifficulty(e.target.value)}>
                <option>Beginner</option>
                <option>Intermediate</option>
                <option>Advanced</option>
              </select>
            </div>
            <button onClick={startQuiz} disabled={loading} className="btn-primary w-full">
              {loading ? <><Loader2 size={16} className="animate-spin" /> Loading...</> : <><GraduationCap size={16} /> Start Quiz</>}
            </button>
          </div>

          <div className="mt-6">
            <h3 className="font-semibold text-sm mb-3 flex items-center gap-2"><History size={16} className="text-indigo-500" /> Quiz History</h3>
            {history.length === 0 ? <p className="text-sm text-slate-500">No quiz attempts yet.</p> : (
              <div className="space-y-2 max-h-72 overflow-auto pr-1">
                {history.map((h) => (
                  <div key={h.id} className="p-3 rounded-xl bg-slate-50 dark:bg-slate-800/60 border border-slate-200 dark:border-slate-700 text-sm">
                    <div className="flex justify-between gap-2"><span className="font-medium">{h.skill_name}</span><span className="text-indigo-600 dark:text-indigo-400 font-semibold">{h.percentage}%</span></div>
                    <div className="text-xs text-slate-500 mt-1">{h.difficulty} • {h.score}/{h.total} • {new Date(h.created_at).toLocaleDateString()}</div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        <div className="xl:col-span-2 space-y-4">
          {result && (
            <div className="card p-6 border-emerald-200 dark:border-emerald-500/20">
              <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
                <div>
                  <p className="text-sm text-slate-500 dark:text-slate-400">Quiz result</p>
                  <h3 className="text-2xl font-bold">{result.attempt.skill_name} ({result.attempt.difficulty})</h3>
                  <p className="text-sm text-slate-500 mt-1">{result.note}</p>
                </div>
                <div className="text-right">
                  <div className="text-3xl font-bold text-indigo-600 dark:text-indigo-400">{result.attempt.percentage}%</div>
                  <div className="text-sm text-slate-500">{result.attempt.score} / {result.attempt.total} correct</div>
                </div>
              </div>
            </div>
          )}

          {questions.length === 0 && !result ? (
            <div className="card p-10 text-center text-slate-500">
              <GraduationCap size={40} className="mx-auto mb-3 text-slate-300" />
              <p className="font-medium text-slate-700 dark:text-slate-200">Ready when you are</p>
              <p className="text-sm mt-1">Choose a skill and start a quiz to assess yourself.</p>
            </div>
          ) : (
            questions.map((q, idx) => {
              const res = result?.results?.find((r) => r.question_id === q.id)
              return (
                <div key={q.id} className="card p-5">
                  <div className="flex items-start justify-between gap-3 mb-3">
                    <p className="font-medium"><span className="text-slate-400 mr-2">Q{idx + 1}.</span>{q.question}</p>
                    {res && (res.is_correct ? <CheckCircle2 className="text-emerald-500 shrink-0" size={20} /> : <XCircle className="text-rose-500 shrink-0" size={20} />)}
                  </div>
                  <div className="space-y-2">
                    {q.options.map((opt, i) => {
                      const selected = answers[q.id] === i
                      const showResult = !!res
                      const isCorrect = res?.correct_option === i
                      const isWrongSelected = showResult && selected && !isCorrect
                      let cls = 'border-slate-200 dark:border-slate-700 hover:bg-slate-50 dark:hover:bg-slate-800'
                      if (showResult && isCorrect) cls = 'border-emerald-300 bg-emerald-50 dark:bg-emerald-500/10 dark:border-emerald-500/30'
                      if (isWrongSelected) cls = 'border-rose-300 bg-rose-50 dark:bg-rose-500/10 dark:border-rose-500/30'
                      if (!showResult && selected) cls = 'border-indigo-400 bg-indigo-50 dark:bg-indigo-500/10 dark:border-indigo-500/30'
                      return (
                        <label key={i} className={`flex items-center gap-3 p-3 rounded-xl border cursor-pointer transition ${cls}`}>
                          <input type="radio" name={`q-${q.id}`} disabled={!!result} checked={selected || false} onChange={() => setAnswers((a) => ({ ...a, [q.id]: i }))} />
                          <span className="text-sm">{opt}</span>
                        </label>
                      )
                    })}
                  </div>
                  {res && (
                    <div className="mt-3 text-sm p-3 rounded-lg bg-slate-50 dark:bg-slate-800/60 text-slate-600 dark:text-slate-300">
                      <span className="font-medium">Explanation: </span>{res.explanation || 'No explanation provided.'}
                    </div>
                  )}
                </div>
              )
            })
          )}

          {questions.length > 0 && !result && (
            <div className="flex justify-end">
              <button onClick={submit} disabled={submitting} className="btn-primary">
                {submitting ? <><Loader2 size={16} className="animate-spin" /> Submitting...</> : 'Submit Quiz'}
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
