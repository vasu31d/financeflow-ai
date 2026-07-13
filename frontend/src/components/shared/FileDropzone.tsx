import { useCallback, useRef, useState } from 'react'
import { motion } from 'framer-motion'
import { UploadCloud } from 'lucide-react'
import { cn } from '@/lib/utils'

export function FileDropzone({
  accept,
  hint,
  onFiles,
  isBusy,
}: {
  accept: string
  hint: string
  onFiles: (files: FileList) => void
  isBusy?: boolean
}) {
  const [isDragging, setIsDragging] = useState(false)
  const inputRef = useRef<HTMLInputElement>(null)

  const handleDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault()
      setIsDragging(false)
      if (e.dataTransfer.files?.length) onFiles(e.dataTransfer.files)
    },
    [onFiles]
  )

  return (
    <motion.div
      onDragOver={(e) => {
        e.preventDefault()
        setIsDragging(true)
      }}
      onDragLeave={() => setIsDragging(false)}
      onDrop={handleDrop}
      onClick={() => inputRef.current?.click()}
      className={cn(
        'relative rounded-[var(--radius-card)] border-2 border-dashed cursor-pointer transition-colors duration-200 flex flex-col items-center justify-center text-center py-12 px-6',
        isDragging ? 'border-flow-400 bg-flow-400/[0.06]' : 'border-white/[0.12] hover:border-white/20 bg-white/[0.02]'
      )}
    >
      <input
        ref={inputRef}
        type="file"
        accept={accept}
        multiple
        className="hidden"
        onChange={(e) => e.target.files && onFiles(e.target.files)}
      />
      <div className={cn('h-12 w-12 rounded-xl flex items-center justify-center mb-4 transition-colors', isDragging ? 'bg-flow-400/20 text-flow-300' : 'bg-white/[0.05] text-mist-400')}>
        <UploadCloud size={22} className={isBusy ? 'animate-pulse' : ''} />
      </div>
      <p className="text-sm font-medium text-mist-100">
        {isBusy ? 'Uploading…' : 'Drag & drop files, or click to browse'}
      </p>
      <p className="text-xs text-mist-400 mt-1">{hint}</p>
    </motion.div>
  )
}
