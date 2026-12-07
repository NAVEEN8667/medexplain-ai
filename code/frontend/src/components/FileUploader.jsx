import { useRef } from 'react'
import { UploadCloud, FileText, Image, X, CheckCircle2 } from 'lucide-react'
import { useFileUpload } from '../hooks/useFileUpload'
import { useReport } from '../context/ReportContext'
import ProgressBar from './ProgressBar'
import ReportPreview from './ReportPreview'

export default function FileUploader() {
  const inputRef = useRef(null)
  const {
    isDragging, uploadProgress, isUploading, previewUrl,
    onDragEnter, onDragLeave, onDragOver, onDrop, onFileInputChange,
  } = useFileUpload()
  const { uploadedFile } = useReport()

  return (
    <div className="w-full">
      {/* Drop zone */}
      <div
        id="drop-zone"
        onDragEnter={onDragEnter}
        onDragLeave={onDragLeave}
        onDragOver={onDragOver}
        onDrop={onDrop}
        onClick={() => !uploadedFile && inputRef.current?.click()}
        className={`relative border-2 border-dashed rounded-2xl transition-all duration-300 cursor-pointer
          ${uploadedFile
            ? 'border-medical-500/60 bg-medical-500/5 cursor-default'
            : 'border-slate-600 hover:border-medical-500/60 hover:bg-medical-500/5'
          }
          ${isDragging ? 'drop-zone-active' : ''}
        `}
        style={{ minHeight: '220px' }}
      >
        {/* Hidden file input */}
        <input
          ref={inputRef}
          type="file"
          accept=".pdf,.jpg,.jpeg,.png"
          className="hidden"
          onChange={onFileInputChange}
          id="file-input"
        />

        <div className="flex flex-col items-center justify-center p-10 text-center">
          {uploadedFile ? (
            /* File selected state */
            <div className="flex flex-col items-center gap-3 animate-fade-in">
              <div className="w-16 h-16 rounded-2xl bg-medical-500/20 flex items-center justify-center">
                {previewUrl
                  ? <Image size={28} className="text-medical-400" />
                  : <FileText size={28} className="text-medical-400" />
                }
              </div>
              <div>
                <p className="font-semibold text-white text-lg">{uploadedFile.name}</p>
                <p className="text-slate-400 text-sm mt-1">
                  {(uploadedFile.size / 1024).toFixed(1)} KB
                </p>
              </div>
              {isUploading
                ? <span className="text-medical-400 text-sm animate-pulse">Uploading…</span>
                : (
                  <span className="flex items-center gap-1 text-green-400 text-sm font-medium">
                    <CheckCircle2 size={15} /> Ready for analysis
                  </span>
                )
              }
            </div>
          ) : (
            /* Empty state */
            <div className={`flex flex-col items-center gap-4 transition-transform duration-300 ${isDragging ? 'scale-110' : ''}`}>
              <div className={`w-20 h-20 rounded-2xl flex items-center justify-center transition-colors duration-300 ${
                isDragging ? 'bg-medical-500/30' : 'bg-slate-800'
              }`}>
                <UploadCloud size={36} className={`transition-colors duration-300 ${isDragging ? 'text-medical-400' : 'text-slate-500'}`} />
              </div>
              <div>
                <p className="text-white font-semibold text-lg">
                  {isDragging ? 'Drop it here!' : 'Drag & drop your report'}
                </p>
                <p className="text-slate-400 text-sm mt-1">or click to browse files</p>
              </div>
              <div className="flex gap-2 flex-wrap justify-center">
                {['PDF', 'JPG', 'PNG'].map((ext) => (
                  <span key={ext} className="px-3 py-1 rounded-full bg-slate-800 text-slate-400 text-xs font-medium border border-slate-700">
                    {ext}
                  </span>
                ))}
                <span className="px-3 py-1 rounded-full bg-slate-800 text-slate-400 text-xs font-medium border border-slate-700">
                  Max 20MB
                </span>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Upload progress */}
      {isUploading && (
        <div className="mt-4 animate-fade-in">
          <ProgressBar progress={uploadProgress} label="Uploading…" />
        </div>
      )}

      {/* Image preview */}
      {previewUrl && !isUploading && (
        <div className="mt-4 animate-slide-up">
          <ReportPreview previewUrl={previewUrl} filename={uploadedFile?.name} />
        </div>
      )}
    </div>
  )
}
