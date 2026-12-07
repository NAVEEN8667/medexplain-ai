import { Activity } from 'lucide-react'

/**
 * LoadingSpinner – displayed while AI is processing the report.
 * @param {string} message - Text shown below the spinner
 */
export default function LoadingSpinner({ message = 'Processing…' }) {
  return (
    <div className="flex flex-col items-center justify-center gap-6 py-16 animate-fade-in">
      {/* Pulsing concentric rings */}
      <div className="relative flex items-center justify-center w-28 h-28">
        <div className="absolute inset-0 rounded-full border-2 border-medical-500/20 animate-ping" style={{ animationDuration: '2s' }} />
        <div className="absolute inset-2 rounded-full border-2 border-medical-500/30 animate-ping" style={{ animationDuration: '2.5s' }} />
        <div className="w-20 h-20 rounded-full bg-gradient-to-br from-medical-600 to-teal-500 flex items-center justify-center shadow-glow animate-pulse-ring">
          <Activity size={32} className="text-white" />
        </div>
      </div>

      <div className="text-center">
        <p className="text-white font-semibold text-lg">{message}</p>
        <p className="text-slate-400 text-sm mt-1">
          AI is reading and interpreting your report…
        </p>
        <div className="flex justify-center gap-1 mt-4">
          {[0, 1, 2].map((i) => (
            <div
              key={i}
              className="w-2 h-2 rounded-full bg-medical-500 animate-bounce"
              style={{ animationDelay: `${i * 0.15}s` }}
            />
          ))}
        </div>
      </div>
    </div>
  )
}
