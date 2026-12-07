/**
 * ReportPreview – shows a thumbnail of an uploaded image report.
 */
export default function ReportPreview({ previewUrl, filename }) {
  if (!previewUrl) return null
  return (
    <div className="glass-card p-4">
      <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-3">Preview</p>
      <img
        src={previewUrl}
        alt={`Preview of ${filename}`}
        className="w-full max-h-64 object-contain rounded-xl border border-white/10"
      />
      <p className="text-slate-400 text-sm mt-2 truncate">{filename}</p>
    </div>
  )
}
