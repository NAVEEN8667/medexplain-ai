import { useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import toast from 'react-hot-toast'
import { analyzeReport } from '../services/api'
import { useReport } from '../context/ReportContext'

/**
 * Hook that drives the AI analysis workflow:
 * - Reads the selected regional language from context
 * - Sends the uploaded file path + language to the backend
 * - Stores the structured JSON result in context
 * - Navigates to the results page on success
 */
export function useAnalysis() {
  const navigate = useNavigate()
  const {
    filePath,
    uploadedFile,
    language,
    setAnalysisResult,
    setIsAnalyzing,
    setError,
  } = useReport()

  const startAnalysis = useCallback(async () => {
    if (!filePath || !uploadedFile) {
      toast.error('Please upload a file first.')
      return
    }

    setIsAnalyzing(true)
    setError(null)

    const langLabel = language !== 'English' ? ` in ${language}` : ''
    const toastId = toast.loading(`🧠 AI is reading your report${langLabel}…`)

    try {
      const response = await analyzeReport(filePath, uploadedFile.name, language)

      if (response.success && response.data) {
        setAnalysisResult(response.data)
        toast.success(`✅ Analysis complete${langLabel}!`, { id: toastId })
        navigate('/results')
      } else {
        throw new Error('Analysis returned empty result.')
      }
    } catch (err) {
      const msg = err.message || 'Analysis failed. Please try again.'
      setError(msg)
      toast.error(msg, { id: toastId })
    } finally {
      setIsAnalyzing(false)
    }
  }, [filePath, uploadedFile, language, setAnalysisResult, setIsAnalyzing, setError, navigate])

  return { startAnalysis }
}
