import { Link } from 'react-router-dom'
import {
  Upload, Brain, Shield, FileText, Activity,
  Microscope, Zap, Globe, ChevronRight, ArrowRight
} from 'lucide-react'

// ── Feature data ─────────────────────────────────────────────────────────────

const FEATURES = [
  {
    icon: Brain,
    color: 'from-medical-600 to-medical-400',
    bg: 'bg-medical-500/10',
    iconColor: 'text-medical-400',
    title: 'AI-Powered Analysis',
    desc: 'Google Gemini 2.5 Flash reads your report and translates complex medical jargon into clear, simple language.',
  },
  {
    icon: Microscope,
    color: 'from-teal-600 to-teal-400',
    bg: 'bg-teal-500/10',
    iconColor: 'text-teal-400',
    title: 'Lab Result Interpretation',
    desc: 'Every test value is color-coded Normal, Mild, or Serious with a plain-English explanation of what it means.',
  },
  {
    icon: Shield,
    color: 'from-green-600 to-green-400',
    bg: 'bg-green-500/10',
    iconColor: 'text-green-400',
    title: 'Safety First',
    desc: 'Our AI never diagnoses. It only explains what\'s in your report, with strict safety guardrails against hallucination.',
  },
  {
    icon: FileText,
    color: 'from-purple-600 to-purple-400',
    bg: 'bg-purple-500/10',
    iconColor: 'text-purple-400',
    title: 'Supports All Report Types',
    desc: 'Blood tests, MRI reports, CT scans, prescriptions, discharge summaries — PDF, JPG, or PNG.',
  },
  {
    icon: Zap,
    color: 'from-amber-600 to-amber-400',
    bg: 'bg-amber-500/10',
    iconColor: 'text-amber-400',
    title: 'Instant Results',
    desc: 'Get a structured, beautifully formatted explanation in seconds — terms, medicines, questions for your doctor.',
  },
  {
    icon: Globe,
    color: 'from-indigo-600 to-indigo-400',
    bg: 'bg-indigo-500/10',
    iconColor: 'text-indigo-400',
    title: 'Future Ready',
    desc: 'Architecture designed for regional language translation, voice explanations, and doctor consultation features.',
  },
]

const REPORT_TYPES = [
  'Blood Tests', 'MRI Reports', 'CT Scans', 'Prescriptions',
  'Discharge Summaries', 'Lab Reports', 'X-Ray Reports', 'ECG Reports',
]

const STEPS = [
  { num: '01', title: 'Upload Your Report', desc: 'Drag & drop or click to upload a PDF, JPG, or PNG of your medical document.' },
  { num: '02', title: 'AI Reads & Analyses', desc: 'Our multi-agent pipeline extracts text, identifies medical entities, and sends it to Gemini AI.' },
  { num: '03', title: 'Get Plain-Language Results', desc: 'Receive a structured, colour-coded explanation with doctor questions and emergency signs.' },
]

// ── Component ─────────────────────────────────────────────────────────────────

export default function LandingPage() {
  return (
    <div className="overflow-x-hidden">
      {/* ── Hero ─────────────────────────────────────────────────────── */}
      <section className="relative min-h-screen flex items-center justify-center pt-20 pb-32 px-6">
        {/* Background orbs */}
        <div className="orb w-96 h-96 bg-medical-700/30 top-20 -left-32" style={{ animationDelay: '0s' }} />
        <div className="orb w-72 h-72 bg-teal-700/20 bottom-20 -right-20" style={{ animationDelay: '2s' }} />

        <div className="relative max-w-5xl mx-auto text-center">
          {/* Badge */}
          <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-medical-500/10 border border-medical-500/20 text-medical-400 text-sm font-medium mb-8 animate-fade-in">
            <Activity size={14} className="animate-pulse" />
            Powered by Google Gemini 2.5 Flash
          </div>

          {/* Headline */}
          <h1 className="font-display text-5xl sm:text-6xl md:text-7xl font-extrabold text-white leading-tight mb-6 animate-slide-up">
            Understand Your<br />
            <span className="gradient-text">Medical Reports</span>
            <br />Instantly
          </h1>

          <p className="text-slate-400 text-lg sm:text-xl max-w-2xl mx-auto mb-10 leading-relaxed animate-slide-up" style={{ animationDelay: '0.1s' }}>
            Upload any medical document — blood test, MRI, CT scan, prescription —
            and receive a clear, patient-friendly explanation in seconds.
            No medical background needed.
          </p>

          {/* CTAs */}
          <div className="flex flex-col sm:flex-row gap-4 justify-center animate-slide-up" style={{ animationDelay: '0.2s' }}>
            <Link to="/upload" id="hero-cta" className="btn-primary text-base py-4 px-8">
              <Upload size={18} />
              Upload Your Report
              <ArrowRight size={16} />
            </Link>
            <a href="#how-it-works" className="btn-secondary text-base py-4 px-8">
              How It Works
              <ChevronRight size={16} />
            </a>
          </div>

          {/* Report type chips */}
          <div className="flex flex-wrap gap-2 justify-center mt-12 animate-fade-in" style={{ animationDelay: '0.3s' }}>
            {REPORT_TYPES.map((type) => (
              <span key={type} className="px-3 py-1.5 rounded-full bg-white/5 border border-white/10 text-slate-400 text-xs font-medium">
                {type}
              </span>
            ))}
          </div>
        </div>
      </section>

      {/* ── How It Works ─────────────────────────────────────────────── */}
      <section id="how-it-works" className="py-24 px-6 bg-slate-900/40">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="section-title mb-4">How It Works</h2>
            <p className="text-slate-400 max-w-xl mx-auto">Three simple steps from upload to understanding</p>
          </div>
          <div className="grid md:grid-cols-3 gap-8">
            {STEPS.map((step, i) => (
              <div key={i} className="glass-card-hover p-8 text-center">
                <div className="font-display text-5xl font-extrabold gradient-text mb-4">{step.num}</div>
                <h3 className="font-display font-bold text-lg text-white mb-3">{step.title}</h3>
                <p className="text-slate-400 text-sm leading-relaxed">{step.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* ── Features ─────────────────────────────────────────────────── */}
      <section id="features" className="py-24 px-6">
        <div className="max-w-6xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="section-title mb-4">Everything You Need</h2>
            <p className="text-slate-400 max-w-xl mx-auto">
              A complete medical report interpretation system built for patients, not doctors.
            </p>
          </div>
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {FEATURES.map(({ icon: Icon, bg, iconColor, title, desc }, i) => (
              <div key={i} className="glass-card-hover p-6">
                <div className={`w-11 h-11 rounded-xl ${bg} flex items-center justify-center mb-4`}>
                  <Icon size={22} className={iconColor} />
                </div>
                <h3 className="font-display font-bold text-white text-lg mb-2">{title}</h3>
                <p className="text-slate-400 text-sm leading-relaxed">{desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* ── Bottom CTA ───────────────────────────────────────────────── */}
      <section className="py-24 px-6">
        <div className="max-w-3xl mx-auto text-center">
          <div className="glass-card p-12 relative overflow-hidden">
            <div className="orb w-64 h-64 bg-medical-700/20 -top-16 -right-16" />
            <div className="relative">
              <h2 className="font-display text-4xl font-extrabold text-white mb-4">
                Ready to Understand<br />Your Report?
              </h2>
              <p className="text-slate-400 mb-8">
                Upload now — it's free, instant, and completely private.
              </p>
              <Link to="/upload" id="bottom-cta" className="btn-primary text-base py-4 px-10 inline-flex">
                <Upload size={18} />
                Upload My Report
                <ArrowRight size={16} />
              </Link>
            </div>
          </div>
        </div>
      </section>
    </div>
  )
}
