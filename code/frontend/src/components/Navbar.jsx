import { useState, useEffect } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { Activity, Upload, ChevronRight, Menu, X } from 'lucide-react'
import LanguageSelector from './LanguageSelector'

export default function Navbar() {
  const [scrolled,   setScrolled]   = useState(false)
  const [menuOpen,   setMenuOpen]   = useState(false)
  const location = useLocation()

  useEffect(() => {
    const handleScroll = () => setScrolled(window.scrollY > 20)
    window.addEventListener('scroll', handleScroll)
    return () => window.removeEventListener('scroll', handleScroll)
  }, [])

  const navLinks = [
    { label: 'Home',   href: '/' },
    { label: 'Upload', href: '/upload' },
  ]

  return (
    <nav
      className={`fixed top-0 left-0 right-0 z-50 transition-all duration-300 ${
        scrolled ? 'bg-slate-950/95 backdrop-blur-xl border-b border-white/5 shadow-xl' : 'bg-transparent'
      }`}
    >
      <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
        {/* Logo */}
        <Link to="/" className="flex items-center gap-3 group">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-medical-500 to-teal-500 flex items-center justify-center shadow-glow transition-transform group-hover:scale-110">
            <Activity size={18} className="text-white" />
          </div>
          <span className="font-display font-bold text-xl text-white">
            Med<span className="gradient-text">Explain AI</span>
          </span>
        </Link>

        {/* Desktop nav */}
        <div className="hidden md:flex items-center gap-6">
          {navLinks.map(({ label, href }) => (
            <Link
              key={href}
              to={href}
              className={`text-sm font-medium transition-colors ${
                location.pathname === href
                  ? 'text-medical-400'
                  : 'text-slate-400 hover:text-white'
              }`}
            >
              {label}
            </Link>
          ))}

          {/* ── Regional language selector ── */}
          <LanguageSelector />

          <Link to="/upload" id="navbar-upload-cta" className="btn-primary text-sm py-2 px-4">
            <Upload size={15} />
            Analyze Report
            <ChevronRight size={14} />
          </Link>
        </div>

        {/* Mobile hamburger */}
        <button
          className="md:hidden p-2 text-slate-400 hover:text-white transition-colors"
          onClick={() => setMenuOpen(!menuOpen)}
          aria-label="Toggle menu"
        >
          {menuOpen ? <X size={22} /> : <Menu size={22} />}
        </button>
      </div>

      {/* Mobile menu */}
      {menuOpen && (
        <div className="md:hidden bg-slate-950/98 backdrop-blur-xl border-b border-white/5 px-6 py-4 flex flex-col gap-4 animate-fade-in">
          {navLinks.map(({ label, href }) => (
            <Link
              key={href}
              to={href}
              className="text-slate-300 hover:text-white transition-colors"
              onClick={() => setMenuOpen(false)}
            >
              {label}
            </Link>
          ))}

          {/* Language selector in mobile menu */}
          <div className="py-1">
            <LanguageSelector />
          </div>

          <Link to="/upload" className="btn-primary justify-center" onClick={() => setMenuOpen(false)}>
            <Upload size={15} /> Analyze Report
          </Link>
        </div>
      )}
    </nav>
  )
}
