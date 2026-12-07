import { useState, useCallback } from 'react'
import toast from 'react-hot-toast'
import { uploadReport } from '../services/api'
import { useReport } from '../context/ReportContext'

const MAX_SIZE_MB = 20
const ALLOWED_TYPES = ['application/pdf', 'image/jpeg', 'image/png', 'image/jpg']
const ALLOWED_EXT   = ['.pdf', '.jpg', '.jpeg', '.png']

/**
 * Hook encapsulating all file-upload logic:
 * - Drag-and-drop event handlers
 * - File validation (type + size)
 * - Upload with progress tracking
 */
export function useFileUpload() {
  const { setUploadedFile, setFilePath, setError } = useReport()
  const [isDragging,   setIsDragging]   = useState(false)
  const [uploadProgress, setUploadProgress] = useState(0)
  const [isUploading,  setIsUploading]  = useState(false)
  const [previewUrl,   setPreviewUrl]   = useState(null)

  const validateFile = useCallback((file) => {
    const ext = '.' + file.name.split('.').pop().toLowerCase()
    const validType = ALLOWED_TYPES.includes(file.type) || ALLOWED_EXT.includes(ext)
    if (!validType) {
      const msg = `❌ "${file.name}" is not supported. Please upload a PDF, JPG, or PNG.`
      toast.error(msg)
      return false
    }
    const sizeMB = file.size / (1024 * 1024)
    if (sizeMB > MAX_SIZE_MB) {
      toast.error(`❌ File is ${sizeMB.toFixed(1)}MB. Maximum allowed size is ${MAX_SIZE_MB}MB.`)
      return false
    }
    return true
  }, [])

  const processFile = useCallback(async (file) => {
    if (!validateFile(file)) return

    setUploadedFile(file)
    setError(null)

    // Generate preview for images
    if (file.type.startsWith('image/')) {
      const url = URL.createObjectURL(file)
      setPreviewUrl(url)
    } else {
      setPreviewUrl(null)
    }

    // Upload to backend
    setIsUploading(true)
    setUploadProgress(0)
    try {
      const result = await uploadReport(file, setUploadProgress)
      setFilePath(result.file_path)
      toast.success('✅ File uploaded successfully!')
    } catch (err) {
      const msg = err.message || 'Upload failed. Please try again.'
      setError(msg)
      toast.error(msg)
      setUploadedFile(null)
    } finally {
      setIsUploading(false)
    }
  }, [validateFile, setUploadedFile, setFilePath, setError])

  // ── Drag-and-drop handlers ───────────────────────────────────────────────
  const onDragEnter = useCallback((e) => { e.preventDefault(); setIsDragging(true)  }, [])
  const onDragLeave = useCallback((e) => { e.preventDefault(); setIsDragging(false) }, [])
  const onDragOver  = useCallback((e) => { e.preventDefault() }, [])
  const onDrop = useCallback((e) => {
    e.preventDefault()
    setIsDragging(false)
    const file = e.dataTransfer.files?.[0]
    if (file) processFile(file)
  }, [processFile])

  const onFileInputChange = useCallback((e) => {
    const file = e.target.files?.[0]
    if (file) processFile(file)
  }, [processFile])

  return {
    isDragging, uploadProgress, isUploading, previewUrl,
    onDragEnter, onDragLeave, onDragOver, onDrop, onFileInputChange,
  }
}
