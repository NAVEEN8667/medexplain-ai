import { MessageCircle } from 'lucide-react'

/**
 * DoctorQuestionsCard – curated list of questions for the patient to ask their doctor.
 */
export default function DoctorQuestionsCard({ questions = [] }) {
  if (!questions.length) return null
  return (
    <div id="doctor-questions-card" className="glass-card p-6 animate-slide-up">
      <div className="flex items-center gap-3 mb-5">
        <div className="w-10 h-10 rounded-xl bg-indigo-500/20 flex items-center justify-center">
          <MessageCircle size={20} className="text-indigo-400" />
        </div>
        <div>
          <h2 className="font-display font-bold text-xl text-white">Questions to Ask Your Doctor</h2>
          <p className="text-slate-500 text-sm">Print or screenshot this list before your appointment</p>
        </div>
      </div>
      <ol className="space-y-3">
        {questions.map((q, i) => (
          <li key={i} className="flex items-start gap-3 p-3 rounded-xl bg-indigo-500/5 border border-indigo-500/20 hover:border-indigo-500/40 transition-colors">
            <span className="flex-shrink-0 w-6 h-6 rounded-full bg-indigo-500/20 text-indigo-400 text-xs font-bold flex items-center justify-center">
              {i + 1}
            </span>
            <span className="text-slate-300 text-sm leading-relaxed">{q}</span>
          </li>
        ))}
      </ol>
    </div>
  )
}
