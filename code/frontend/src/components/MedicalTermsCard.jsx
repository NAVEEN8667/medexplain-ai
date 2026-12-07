import { BookOpen, ChevronDown, ChevronUp } from 'lucide-react'
import { useState } from 'react'

function TermItem({ term, simple_explanation, importance }) {
  const [open, setOpen] = useState(false)
  return (
    <div className="border border-white/10 rounded-xl overflow-hidden">
      <button
        className="w-full flex items-center justify-between px-4 py-3 text-left hover:bg-white/5 transition-colors"
        onClick={() => setOpen(!open)}
      >
        <span className="font-semibold text-medical-300">{term}</span>
        {open ? <ChevronUp size={16} className="text-slate-400" /> : <ChevronDown size={16} className="text-slate-400" />}
      </button>
      {open && (
        <div className="px-4 pb-4 space-y-2 animate-fade-in bg-white/[0.02]">
          <p className="text-slate-300 text-sm">{simple_explanation}</p>
          {importance && (
            <p className="text-xs text-slate-500 italic border-t border-white/5 pt-2">
              Why it matters: {importance}
            </p>
          )}
        </div>
      )}
    </div>
  )
}

/**
 * MedicalTermsCard – accordion list of medical terms with plain-English explanations.
 */
export default function MedicalTermsCard({ terms = [] }) {
  if (!terms.length) return null
  return (
    <div id="medical-terms-card" className="glass-card p-6 animate-slide-up">
      <div className="flex items-center gap-3 mb-5">
        <div className="w-10 h-10 rounded-xl bg-teal-500/20 flex items-center justify-center">
          <BookOpen size={20} className="text-teal-400" />
        </div>
        <div>
          <h2 className="font-display font-bold text-xl text-white">Medical Terms Explained</h2>
          <p className="text-slate-500 text-sm">{terms.length} term{terms.length !== 1 ? 's' : ''} found</p>
        </div>
      </div>
      <div className="space-y-2">
        {terms.map((t, i) => (
          <TermItem key={i} {...t} />
        ))}
      </div>
    </div>
  )
}
