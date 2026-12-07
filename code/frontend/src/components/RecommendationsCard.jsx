import { Heart, CheckCircle2 } from 'lucide-react'

/**
 * RecommendationsCard – bulleted list of health recommendations from the AI.
 */
export default function RecommendationsCard({ recommendations = [] }) {
  if (!recommendations.length) return null
  return (
    <div id="recommendations-card" className="glass-card p-6 animate-slide-up">
      <div className="flex items-center gap-3 mb-5">
        <div className="w-10 h-10 rounded-xl bg-green-500/20 flex items-center justify-center">
          <Heart size={20} className="text-green-400" />
        </div>
        <h2 className="font-display font-bold text-xl text-white">Recommendations</h2>
      </div>
      <ul className="space-y-3">
        {recommendations.map((rec, i) => (
          <li key={i} className="flex items-start gap-3">
            <CheckCircle2 size={17} className="text-green-400 flex-shrink-0 mt-0.5" />
            <span className="text-slate-300 text-sm leading-relaxed">{rec}</span>
          </li>
        ))}
      </ul>
    </div>
  )
}
