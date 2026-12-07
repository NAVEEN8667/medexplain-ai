import { Pill } from 'lucide-react'

/**
 * MedicinesCard – lists medicines found in the report with simple purpose explanations.
 */
export default function MedicinesCard({ medicines = [] }) {
  if (!medicines.length) return null
  return (
    <div id="medicines-card" className="glass-card p-6 animate-slide-up">
      <div className="flex items-center gap-3 mb-5">
        <div className="w-10 h-10 rounded-xl bg-blue-500/20 flex items-center justify-center">
          <Pill size={20} className="text-blue-400" />
        </div>
        <div>
          <h2 className="font-display font-bold text-xl text-white">Medicines</h2>
          <p className="text-slate-500 text-sm">{medicines.length} medicine{medicines.length !== 1 ? 's' : ''} mentioned</p>
        </div>
      </div>
      <div className="grid sm:grid-cols-2 gap-3">
        {medicines.map((med, i) => (
          <div key={i} className="flex gap-3 p-4 rounded-xl bg-white/5 border border-white/10 hover:border-blue-500/30 transition-colors">
            <div className="w-8 h-8 rounded-lg bg-blue-500/20 flex-shrink-0 flex items-center justify-center mt-0.5">
              <Pill size={14} className="text-blue-400" />
            </div>
            <div>
              <p className="font-semibold text-white text-sm">{med.name}</p>
              <p className="text-slate-400 text-xs mt-1 leading-relaxed">{med.purpose}</p>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
