import { useState, useRef, useEffect } from 'react'
import { Globe, ChevronDown, Check } from 'lucide-react'
import { useReport } from '../context/ReportContext'

/**
 * Top 10 Indian regional languages with flag, native name and code.
 * English is included as the default / fallback option.
 */
export const INDIAN_LANGUAGES = [
  { code: 'en',  name: 'English',   native: 'English',   flag: '🇬🇧' },
  { code: 'hi',  name: 'Hindi',     native: 'हिन्दी',    flag: '🇮🇳' },
  { code: 'ta',  name: 'Tamil',     native: 'தமிழ்',     flag: '🌺' },
  { code: 'te',  name: 'Telugu',    native: 'తెలుగు',    flag: '🌸' },
  { code: 'kn',  name: 'Kannada',   native: 'ಕನ್ನಡ',    flag: '🏵️' },
  { code: 'ml',  name: 'Malayalam', native: 'മലയാളം',    flag: '🌴' },
  { code: 'bn',  name: 'Bengali',   native: 'বাংলা',     flag: '🌿' },
  { code: 'mr',  name: 'Marathi',   native: 'मराठी',     flag: '🔷' },
  { code: 'gu',  name: 'Gujarati',  native: 'ગુજરાતી',   flag: '🌻' },
  { code: 'pa',  name: 'Punjabi',   native: 'ਪੰਜਾਬੀ',   flag: '🌾' },
]

export default function LanguageSelector() {
  const { language, setLanguage } = useReport()
  const [open, setOpen] = useState(false)
  const ref = useRef(null)

  const selected = INDIAN_LANGUAGES.find(l => l.name === language) ?? INDIAN_LANGUAGES[0]

  // Close dropdown when clicking outside
  useEffect(() => {
    const handler = (e) => {
      if (ref.current && !ref.current.contains(e.target)) setOpen(false)
    }
    document.addEventListener('mousedown', handler)
    return () => document.removeEventListener('mousedown', handler)
  }, [])

  const handleSelect = (lang) => {
    setLanguage(lang.name)
    setOpen(false)
  }

  return (
    <div ref={ref} className="language-selector-wrapper">
      {/* Trigger button */}
      <button
        id="language-selector-btn"
        aria-haspopup="listbox"
        aria-expanded={open}
        aria-label="Select report language"
        onClick={() => setOpen(!open)}
        className="language-selector-trigger"
      >
        <Globe size={14} className="language-globe-icon" />
        <span className="language-flag">{selected.flag}</span>
        <span className="language-name">{selected.native}</span>
        <ChevronDown
          size={13}
          className={`language-chevron ${open ? 'language-chevron--open' : ''}`}
        />
      </button>

      {/* Dropdown */}
      {open && (
        <div
          role="listbox"
          aria-label="Indian regional languages"
          className="language-dropdown"
        >
          <p className="language-dropdown-label">Report Language</p>
          {INDIAN_LANGUAGES.map((lang) => {
            const isActive = lang.name === language
            return (
              <button
                key={lang.code}
                role="option"
                aria-selected={isActive}
                id={`lang-option-${lang.code}`}
                onClick={() => handleSelect(lang)}
                className={`language-option ${isActive ? 'language-option--active' : ''}`}
              >
                <span className="language-option-flag">{lang.flag}</span>
                <span className="language-option-texts">
                  <span className="language-option-native">{lang.native}</span>
                  <span className="language-option-en">{lang.name}</span>
                </span>
                {isActive && <Check size={13} className="language-option-check" />}
              </button>
            )
          })}
        </div>
      )}
    </div>
  )
}
