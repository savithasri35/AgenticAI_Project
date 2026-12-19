import { CheckCircle2, AlertCircle, Info, X } from 'lucide-react'

const styles = {
  success: 'border-emerald-200 bg-emerald-50 text-emerald-800 dark:border-emerald-500/20 dark:bg-emerald-500/10 dark:text-emerald-300',
  error: 'border-rose-200 bg-rose-50 text-rose-800 dark:border-rose-500/20 dark:bg-rose-500/10 dark:text-rose-300',
  info: 'border-indigo-200 bg-indigo-50 text-indigo-800 dark:border-indigo-500/20 dark:bg-indigo-500/10 dark:text-indigo-300',
}

const icons = { success: CheckCircle2, error: AlertCircle, info: Info }

export default function Toast({ toast, onClose }) {
  if (!toast) return null
  const Icon = icons[toast.type] || Info
  return (
    <div className="fixed top-4 right-4 z-50 animate-in">
      <div className={`flex items-start gap-3 min-w-[280px] max-w-sm border rounded-xl px-4 py-3 shadow-lg ${styles[toast.type] || styles.info}`}>
        <Icon size={18} className="mt-0.5 shrink-0" />
        <div className="text-sm flex-1">{toast.message}</div>
        <button onClick={onClose} className="opacity-70 hover:opacity-100"><X size={16} /></button>
      </div>
    </div>
  )
}
