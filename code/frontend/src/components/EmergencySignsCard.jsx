import { ShieldAlert, AlertTriangle } from 'lucide-react'

/**
 * EmergencySignsCard – prominently displays emergency warning signs in red.
 * Only rendered if the AI identified any emergency indicators.
 */
export default function EmergencySignsCard({ signs = [] }) {
  if (!signs.length) return null
  return (
    <div id="emergency-signs-card" className="relative overflow-hidden rounded-2xl border border-red-500/40 bg-red-500/10 p-6 animate-slide-up">
      {/* Background glow */}
      <div className="absolute inset-0 bg-gradient-to-br from-red-500/10 to-transparent pointer-events-none" />

      <div className="relative">
        <div className="flex items-center gap-3 mb-5">
          <div className="w-10 h-10 rounded-xl bg-red-500/30 flex items-center justify-center">
            <ShieldAlert size={20} className="text-red-400" />
          </div>
          <div>
            <h2 className="font-display font-bold text-xl text-red-300">⚠ Emergency Warning Signs</h2>
            <p className="text-red-400/70 text-sm">Seek immediate medical attention if you experience any of the following</p>
          </div>
        </div>
        <ul className="space-y-3">
          {signs.map((sign, i) => (
            <li key={i} className="flex items-start gap-3">
              <AlertTriangle size={16} className="text-red-400 flex-shrink-0 mt-0.5" />
              <span className="text-red-200 text-sm leading-relaxed">{sign}</span>
            </li>
          ))}
        </ul>
      </div>
    </div>
  )
}
