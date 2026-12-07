import { ClipboardList } from 'lucide-react'

/**
 * SummaryCard – displays the plain-language patient summary at the top of results.
 */
export default function SummaryCard({ summary }) {
  if (!summary) return null
  return (
    <div id="summary-card" className="glass-card p-6 animate-slide-up">
      <div className="flex items-center gap-3 mb-4">
        <div className="w-10 h-10 rounded-xl bg-medical-500/20 flex items-center justify-center">
          <ClipboardList size={20} className="text-medical-400" />
        </div>
        <h2 className="font-display font-bold text-xl text-white">Patient Summary</h2>
      </div>
      <p className="text-slate-300 leading-relaxed text-[15px]">{summary}</p>
    </div>
  )
}
