/**
 * ProgressBar – animated gradient progress indicator.
 * @param {number} progress - 0 to 100
 * @param {string} label    - Label text shown above the bar
 */
export default function ProgressBar({ progress = 0, label = '' }) {
  return (
    <div>
      {label && (
        <div className="flex justify-between mb-2">
          <span className="text-sm text-slate-400">{label}</span>
          <span className="text-sm font-semibold text-medical-400">{progress}%</span>
        </div>
      )}
      <div className="w-full h-2 bg-slate-800 rounded-full overflow-hidden">
        <div
          className="progress-bar-fill h-full rounded-full"
          style={{ width: `${progress}%` }}
        />
      </div>
    </div>
  )
}
