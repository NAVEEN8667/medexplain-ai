import { createContext, useContext, useState } from 'react'

/** @type {React.Context} */
const ReportContext = createContext(null)

/**
 * Provides global state for the uploaded file, AI analysis results,
 * and the selected regional language for report generation.
 * Wraps the entire app so any component can access report data without prop-drilling.
 */
export function ReportProvider({ children }) {
  const [uploadedFile, setUploadedFile]     = useState(null)   // File object
  const [filePath, setFilePath]             = useState('')      // Temp path from backend
  const [analysisResult, setAnalysisResult] = useState(null)   // Structured JSON from AI
  const [isAnalyzing, setIsAnalyzing]       = useState(false)  // Loading state
  const [error, setError]                   = useState(null)   // Error message
  const [language, setLanguage]             = useState('English') // Selected regional language

  /** Reset all state – used when starting a new upload */
  const reset = () => {
    setUploadedFile(null)
    setFilePath('')
    setAnalysisResult(null)
    setIsAnalyzing(false)
    setError(null)
    // language is intentionally preserved across resets
  }

  return (
    <ReportContext.Provider
      value={{
        uploadedFile, setUploadedFile,
        filePath, setFilePath,
        analysisResult, setAnalysisResult,
        isAnalyzing, setIsAnalyzing,
        error, setError,
        language, setLanguage,
        reset,
      }}
    >
      {children}
    </ReportContext.Provider>
  )
}

/** Hook to consume report context in any component. */
export function useReport() {
  const ctx = useContext(ReportContext)
  if (!ctx) throw new Error('useReport must be used inside <ReportProvider>')
  return ctx
}
