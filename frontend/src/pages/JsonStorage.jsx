import { useState, useEffect } from 'react'
import { jsonStorageAPI } from '../services/api.js'

function JsonStorage() {
  const [items, setItems] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [showForm, setShowForm] = useState(false)
  const [viewingItem, setViewingItem] = useState(null)
  const [formData, setFormData] = useState({ key: '', data: '' })

  useEffect(() => { loadItems() }, [])

  const loadItems = async () => {
    setLoading(true)
    setError('')
    try {
      const data = await jsonStorageAPI.list()
      setItems(Array.isArray(data) ? data : data.items || data.keys || [])
    } catch (err) {
      setError(err.message)
      setItems([])
    } finally {
      setLoading(false)
    }
  }

  const resetForm = () => {
    setFormData({ key: '', data: '' })
    setShowForm(false)
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')

    let parsedData
    try {
      parsedData = JSON.parse(formData.data)
    } catch {
      setError('Invalid JSON. Please check syntax.')
      return
    }

    try {
      await jsonStorageAPI.store(formData.key, parsedData)
      resetForm()
      loadItems()
    } catch (err) {
      setError(err.message)
    }
  }

  const handleView = async (key) => {
    try {
      const data = await jsonStorageAPI.get(key)
      setViewingItem({ key, data })
    } catch (err) {
      setError(err.message)
    }
  }

  const handleDelete = async (key) => {
    if (!window.confirm(`Delete "${key}" from S3?`)) return
    try {
      await jsonStorageAPI.delete(key)
      loadItems()
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <div className="page-json-storage">
      <div className="page-header">
        <h1>🗃️ S3 JSON Storage</h1>
        <button className="btn btn-primary" onClick={() => { resetForm(); setShowForm(true) }}>
          + Store JSON
        </button>
      </div>

      <p className="page-description">
        Store and retrieve JSON data directly in AWS S3 buckets. Data is stored as .json files.
      </p>

      {error && <div className="alert alert-error">{error}</div>}

      {/* Store Form */}
      {showForm && (
        <div className="modal-overlay" onClick={resetForm}>
          <div className="modal modal-lg" onClick={e => e.stopPropagation()}>
            <div className="modal-header">
              <h2>Store JSON in S3</h2>
              <button className="btn-close" onClick={resetForm}>×</button>
            </div>
            <form onSubmit={handleSubmit} className="modal-form">
              <div className="form-group">
                <label>Key (S3 object name) *</label>
                <input
                  value={formData.key}
                  onChange={e => setFormData(p => ({ ...p, key: e.target.value }))}
                  placeholder="e.g., reports/monthly-summary"
                  required
                />
              </div>
              <div className="form-group">
                <label>JSON Data *</label>
                <textarea
                  value={formData.data}
                  onChange={e => setFormData(p => ({ ...p, data: e.target.value }))}
                  placeholder='{"report": "monthly", "data": [...]}'
                  rows="10"
                  className="code-textarea"
                  required
                />
              </div>
              <div className="modal-actions">
                <button type="button" className="btn btn-outline" onClick={resetForm}>Cancel</button>
                <button type="submit" className="btn btn-primary">Store in S3</button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* View Modal */}
      {viewingItem && (
        <div className="modal-overlay" onClick={() => setViewingItem(null)}>
          <div className="modal modal-lg" onClick={e => e.stopPropagation()}>
            <div className="modal-header">
              <h2>🗃️ {viewingItem.key}</h2>
              <button className="btn-close" onClick={() => setViewingItem(null)}>×</button>
            </div>
            <div className="modal-body">
              <pre className="json-preview">
                {JSON.stringify(viewingItem.data, null, 2)}
              </pre>
            </div>
          </div>
        </div>
      )}

      {/* Items List */}
      {loading ? (
        <div className="loading">Loading S3 items...</div>
      ) : items.length === 0 ? (
        <div className="empty-state">
          <span className="empty-icon">🗃️</span>
          <h3>No JSON data in S3</h3>
          <p>Store your first JSON object in S3!</p>
        </div>
      ) : (
        <div className="cards-grid">
          {items.map((item, index) => {
            const key = typeof item === 'string' ? item : item.key || item.Key
            return (
              <div key={key || index} className="document-card">
                <div className="card-header">
                  <h3>{key}</h3>
                  <span className="card-badge badge-s3">S3</span>
                </div>
                <p className="card-meta">Stored in AWS S3 Bucket</p>
                <div className="card-actions">
                  <button className="btn btn-sm btn-outline" onClick={() => handleView(key)}>View</button>
                  <button className="btn btn-sm btn-danger" onClick={() => handleDelete(key)}>Delete</button>
                </div>
              </div>
            )
          })}
        </div>
      )}
    </div>
  )
}

export default JsonStorage
