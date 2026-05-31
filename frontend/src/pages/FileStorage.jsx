import { useState, useEffect, useRef } from 'react'
import { filesAPI } from '../services/api.js'

function FileStorage() {
  const [files, setFiles] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [uploading, setUploading] = useState(false)
  const [dragActive, setDragActive] = useState(false)
  const fileInputRef = useRef(null)

  useEffect(() => { loadFiles() }, [])

  const loadFiles = async () => {
    setLoading(true)
    setError('')
    try {
      const data = await filesAPI.list()
      setFiles(Array.isArray(data) ? data : data.files || data.items || [])
    } catch (err) {
      setError(err.message)
      setFiles([])
    } finally {
      setLoading(false)
    }
  }

  const handleUpload = async (file) => {
    if (!file) return
    setUploading(true)
    setError('')
    try {
      await filesAPI.upload(file)
      loadFiles()
    } catch (err) {
      setError(err.message)
    } finally {
      setUploading(false)
    }
  }

  const handleFileInput = (e) => {
    const file = e.target.files[0]
    if (file) handleUpload(file)
  }

  const handleDrop = (e) => {
    e.preventDefault()
    setDragActive(false)
    const file = e.dataTransfer.files[0]
    if (file) handleUpload(file)
  }

  const handleDrag = (e) => {
    e.preventDefault()
    if (e.type === 'dragenter' || e.type === 'dragover') setDragActive(true)
    if (e.type === 'dragleave') setDragActive(false)
  }

  const handleDownload = async (filename) => {
    try {
      const blob = await filesAPI.download(filename)
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = filename
      a.click()
      window.URL.revokeObjectURL(url)
    } catch (err) {
      setError(err.message)
    }
  }

  const handleDelete = async (filename) => {
    if (!window.confirm(`Delete file "${filename}"?`)) return
    try {
      await filesAPI.delete(filename)
      loadFiles()
    } catch (err) {
      setError(err.message)
    }
  }

  const formatSize = (bytes) => {
    if (!bytes) return '-'
    if (bytes < 1024) return bytes + ' B'
    if (bytes < 1048576) return (bytes / 1024).toFixed(1) + ' KB'
    return (bytes / 1048576).toFixed(1) + ' MB'
  }

  const getFileIcon = (filename) => {
    const ext = filename?.split('.').pop()?.toLowerCase()
    const icons = {
      pdf: '📕', doc: '📘', docx: '📘', txt: '📝',
      jpg: '🖼️', jpeg: '🖼️', png: '🖼️', gif: '🖼️',
      mp3: '🎵', mp4: '🎬', zip: '📦', csv: '📊',
      json: '🗃️', xml: '📋', py: '🐍', js: '⚡'
    }
    return icons[ext] || '📎'
  }

  return (
    <div className="page-files">
      <div className="page-header">
        <h1>☁️ File Storage (S3)</h1>
      </div>

      <p className="page-description">
        Upload and manage files in AWS S3. Files are processed by Lambda functions automatically.
      </p>

      {error && <div className="alert alert-error">{error}</div>}

      {/* Upload Zone */}
      <div
        className={`upload-zone ${dragActive ? 'drag-active' : ''} ${uploading ? 'uploading' : ''}`}
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
        onClick={() => fileInputRef.current?.click()}
      >
        <input
          ref={fileInputRef}
          type="file"
          onChange={handleFileInput}
          style={{ display: 'none' }}
        />
        {uploading ? (
          <>
            <span className="upload-icon">⏳</span>
            <h3>Uploading...</h3>
          </>
        ) : (
          <>
            <span className="upload-icon">☁️</span>
            <h3>Drop files here or click to upload</h3>
            <p>Files are stored in S3 and processed by AWS Lambda</p>
          </>
        )}
      </div>

      {/* Files List */}
      {loading ? (
        <div className="loading">Loading files...</div>
      ) : files.length === 0 ? (
        <div className="empty-state">
          <span className="empty-icon">☁️</span>
          <h3>No files uploaded</h3>
          <p>Drag and drop or click to upload your first file!</p>
        </div>
      ) : (
        <div className="files-list">
          <div className="files-header">
            <span>File</span>
            <span>Size</span>
            <span>Actions</span>
          </div>
          {files.map((file, index) => {
            const filename = typeof file === 'string' ? file : file.filename || file.key || file.Key
            const size = file.size || file.Size
            return (
              <div key={filename || index} className="file-item">
                <div className="file-info">
                  <span className="file-icon">{getFileIcon(filename)}</span>
                  <span className="file-name">{filename}</span>
                </div>
                <span className="file-size">{formatSize(size)}</span>
                <div className="file-actions">
                  <button className="btn btn-sm btn-outline" onClick={() => handleDownload(filename)}>
                    ⬇️ Download
                  </button>
                  <button className="btn btn-sm btn-danger" onClick={() => handleDelete(filename)}>
                    Delete
                  </button>
                </div>
              </div>
            )
          })}
        </div>
      )}
    </div>
  )
}

export default FileStorage
