import { BarChart3, TrendingUp, TrendingDown, Minus } from 'lucide-react'

const STATUS_CONFIG = {
  'Normal':            { cls: 'badge-normal',   icon: Minus,       label: 'Normal' },
  'Mildly Abnormal':   { cls: 'badge-mild',     icon: TrendingUp,  label: 'Mild' },
  'Seriously Abnormal':{ cls: 'badge-serious',  icon: TrendingDown,label: 'Serious' },
  'Not Determined':    { cls: 'badge-neutral',  icon: Minus,       label: 'Not Determined' },
}

function StatusBadge({ status }) {
  const cfg = STATUS_CONFIG[status] ?? STATUS_CONFIG['Not Determined']
  const Icon = cfg.icon
  return (
    <span className={cfg.cls}>
      <Icon size={11} />
      {cfg.label}
    </span>
  )
}

/**
 * TestResultsTable – color-coded table of lab/test results.
 * Green = Normal, Yellow = Mildly Abnormal, Red = Seriously Abnormal.
 */
export default function TestResultsTable({ results = [] }) {
  if (!results.length) return null
  return (
    <div id="test-results-card" className="glass-card p-6 animate-slide-up">
      <div className="flex items-center gap-3 mb-5">
        <div className="w-10 h-10 rounded-xl bg-purple-500/20 flex items-center justify-center">
          <BarChart3 size={20} className="text-purple-400" />
        </div>
        <div>
          <h2 className="font-display font-bold text-xl text-white">Test Results</h2>
          <p className="text-slate-500 text-sm">{results.length} parameter{results.length !== 1 ? 's' : ''}</p>
        </div>
      </div>

      {/* Color legend */}
      <div className="flex flex-wrap gap-3 mb-4">
        <span className="badge-normal"><Minus size={10} /> Normal</span>
        <span className="badge-mild"><TrendingUp size={10} /> Mild</span>
        <span className="badge-serious"><TrendingDown size={10} /> Serious</span>
        <span className="badge-neutral"><Minus size={10} /> Not Determined</span>
      </div>

      {/* Responsive table wrapper */}
      <div className="overflow-x-auto rounded-xl border border-white/10">
        <table className="w-full text-sm">
          <thead>
            <tr className="bg-white/5 text-slate-400 text-left">
              <th className="px-4 py-3 font-medium">Parameter</th>
              <th className="px-4 py-3 font-medium">Your Value</th>
              <th className="px-4 py-3 font-medium hidden sm:table-cell">Normal Range</th>
              <th className="px-4 py-3 font-medium">Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-white/5">
            {results.map((r, i) => (
              <tr
                key={i}
                className={`transition-colors hover:bg-white/5 ${
                  r.status === 'Seriously Abnormal'
                    ? 'bg-red-500/5'
                    : r.status === 'Mildly Abnormal'
                    ? 'bg-amber-500/5'
                    : r.status === 'Not Determined'
                    ? 'bg-slate-500/5'
                    : ''
                }`}
              >
                <td className="px-4 py-3">
                  <p className="font-medium text-white">{r.parameter}</p>
                  {r.meaning && (
                    <p className="text-xs text-slate-500 mt-0.5 max-w-xs">{r.meaning}</p>
                  )}
                  {r.range_source?.startsWith('standard_range') && (
                    <p className="text-[10px] text-slate-500 mt-1 italic">
                      {r.range_note || 'Compared with a standard adult range (not given in your report)'}
                    </p>
                  )}
                </td>
                <td className="px-4 py-3 font-semibold text-white">{r.value || '—'}</td>
                <td className="px-4 py-3 text-slate-400 hidden sm:table-cell">{r.normal_range || '—'}</td>
                <td className="px-4 py-3">
                  <div className="flex items-center gap-1.5 flex-wrap">
                    <StatusBadge status={r.status} />
                    {r.unit_assumed && (
                      <span className="px-1.5 py-0.5 rounded text-[10px] font-semibold bg-amber-500/20 text-amber-300 border border-amber-500/30 whitespace-nowrap" title="Unit was not specified in report and was assumed">
                        Unit assumed
                      </span>
                    )}
                    {r.status_source && r.status_source !== 'llm' && (
                      <span className="px-1.5 py-0.5 rounded text-[10px] font-semibold bg-sky-500/20 text-sky-300 border border-sky-500/30 whitespace-nowrap" title="Clinically validated against reference range">
                        Rule-checked
                      </span>
                    )}
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
