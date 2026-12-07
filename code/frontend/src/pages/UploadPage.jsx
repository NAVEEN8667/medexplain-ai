import { useNavigate } from 'react-router-dom'
import { Brain, RefreshCw, AlertCircle, Sparkles, Globe } from 'lucide-react'
import FileUploader from '../components/FileUploader'
import LoadingSpinner from '../components/LoadingSpinner'
import { useReport } from '../context/ReportContext'
import { useAnalysis } from '../hooks/useAnalysis'
import { INDIAN_LANGUAGES } from '../components/LanguageSelector'

export default function UploadPage() {
  const navigate  = useNavigate()
  const { uploadedFile, filePath, isAnalyzing, error, reset, language } = useReport()
  const { startAnalysis } = useAnalysis()
  const langInfo = INDIAN_LANGUAGES.find(l => l.name === language) ?? INDIAN_LANGUAGES[0]

  const canAnalyze = !!uploadedFile && !!filePath && !isAnalyzing

  return (
    <div className="min-h-screen pt-28 pb-20 px-6">
      {/* Background orbs */}
      <div className="orb w-80 h-80 bg-medical-700/20 top-10 -left-24 pointer-events-none" />
      <div className="orb w-64 h-64 bg-teal-700/15 bottom-10 -right-16 pointer-events-none" style={{ animationDelay: '1.5s' }} />

      <div className="relative max-w-2xl mx-auto">
        {/* Header */}
        <div className="text-center mb-10 animate-slide-up">
          <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-medical-500/10 border border-medical-500/20 text-medical-400 text-sm font-medium mb-6">
            <Sparkles size={14} />
            AI Medical Report Interpreter
          </div>
          <h1 className="font-display text-4xl font-extrabold text-white mb-3">
            Upload Your Report
          </h1>
          <p className="text-slate-400">
            PDF, JPG, or PNG · Max 20MB · Blood tests, MRIs, prescriptions &amp; more
          </p>
          {/* Language indicator */}
          <div className="inline-flex items-center gap-2 mt-4 px-3 py-1.5 rounded-full bg-slate-800/70 border border-white/10 text-slate-300 text-xs">
            <Globe size={12} className="text-medical-400" />
            Report will be generated in
            <span className="font-semibold text-white">{langInfo.flag} {langInfo.native}</span>
            <span className="text-slate-500">· change from top menu</span>
          </div>
        </div>

        {/* Main card */}
        <div className="glass-card p-8 animate-slide-up" style={{ animationDelay: '0.1s' }}>
          {isAnalyzing ? (
            <LoadingSpinner message="Analysing your medical report…" />
          ) : (
            <>
              <FileUploader />

              {/* Error display */}
              {error && (
                <div className="mt-4 flex items-start gap-3 p-4 rounded-xl bg-red-500/10 border border-red-500/30 text-red-300 text-sm animate-fade-in">
                  <AlertCircle size={17} className="flex-shrink-0 mt-0.5" />
                  <p>{error}</p>
                </div>
              )}

              {/* Actions */}
              <div className="flex flex-col sm:flex-row gap-3 mt-6">
                <button
                  id="analyze-btn"
                  onClick={startAnalysis}
                  disabled={!canAnalyze}
                  className="btn-primary flex-1 justify-center py-3.5"
                >
                  <Brain size={18} />
                  {isAnalyzing ? 'Analysing…' : 'Analyse with AI'}
                </button>
                {uploadedFile && (
                  <button
                    onClick={reset}
                    className="btn-secondary py-3.5 px-5"
                    title="Start over"
                  >
                    <RefreshCw size={16} />
                    Reset
                  </button>
                )}
              </div>
            </>
          )}
        </div>

        {/* Privacy note */}
        <p className="text-center text-slate-600 text-xs mt-6 animate-fade-in">
          🔒 Your file is processed locally and automatically deleted after analysis.
          Nothing is stored permanently.
        </p>
      </div>
    </div>
  )
}
