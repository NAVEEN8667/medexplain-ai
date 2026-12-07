import axios from 'axios'

/**
 * Axios instance configured to talk to the FastAPI backend.
 * In development, Vite proxies /api → http://localhost:8000
 */
const api = axios.create({
  baseURL: '/api',
  timeout: 120_000, // 2-minute timeout for AI analysis
  headers: { 'Content-Type': 'application/json' },
})

// ── Response interceptor: normalise errors ──────────────────────────────────
api.interceptors.response.use(
  (response) => response,
  (error) => {
    const message =
      error.response?.data?.detail ||
      error.response?.data?.message ||
      error.message ||
      'An unexpected error occurred.'
    return Promise.reject(new Error(message))
  }
)

// ── API methods ──────────────────────────────────────────────────────────────

/**
 * Upload a medical report file.
 * @param {File} file - The file to upload.
 * @param {function} onProgress - Progress callback (0-100).
 */
export async function uploadReport(file, onProgress) {
  const formData = new FormData()
  formData.append('file', file)

  const response = await api.post('/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
    onUploadProgress: (event) => {
      if (event.total) {
        const pct = Math.round((event.loaded / event.total) * 100)
        onProgress?.(pct)
      }
    },
  })
  return response.data
}

/**
 * Trigger AI analysis on an already-uploaded file.
 * @param {string} filePath - Temp path returned from /upload.
 * @param {string} filename - Original filename.
 * @param {string} language - Regional language for AI response (default: "English").
 */
export async function analyzeReport(filePath, filename, language = 'English') {
  const response = await api.post('/analyze', {
    file_path: filePath,
    filename,
    language,
  })
  return response.data
}

/**
 * Health check – verify backend is up.
 */
export async function checkHealth() {
  const response = await api.get('/health')
  return response.data
}

export default api
