import { useState, useEffect } from 'react'
import { documentsAPI } from '../services/api.js'

function Documents() {
  const [documents, setDocuments] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [showForm, setShowForm] = useState(false)
  const [editingDoc, setEditingDoc] = useState(null)
  const [viewingDoc, setViewingDoc] = useState(null)
  const [formData, setFormData] = useState({ key: '', content: '' })

  useEffect(() => { loadDocuments() }, [])

  const loadDocuments = async () => {
    setLoading(true)
    setError('')
    try {
      const data = await documentsAPI.getAll()
      setDocuments(Array.isArray(data) ? data : data.documents || data.items || [])
    } catch (err) {
      setError(err.message)
      setDocuments([])
    } finally {
      setLoading(false)
    }
  }

  const resetForm = () => {
    setFormData({ key: '', content: '' })
    setEditingDoc(null)
    setShowForm(false)
  }

  const handleEdit = (doc) => {
    setFormData({
      key: doc.document_key,
      content: JSON.stringify(doc.data || {}, null, 2)
    })
    setEditingDoc(doc)
    setShowForm(true)
  }

  const handleView = async (doc) => {
    try {
      const fullDoc = await documentsAPI.getById(doc.id)
      setViewingDoc(fullDoc)
    } catch (err) {
      setError(err.message)
    }
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    
    let parsedContent
    try {
      parsedContent = JSON.parse(formData.content)
    } catch {
      setError('Invalid JSON content. Please check your JSON syntax.')
      return
    }

    try {
      if (editingDoc) {
        await documentsAPI.update(formData.key, parsedContent)
      } else {
        await documentsAPI.create(formData.key, parsedContent)
      }
      resetForm()
      loadDocuments()
    } catch (err) {
      setError(err.message)
    }
  }

  const handleDelete = async (docKey) => {
    if (!window.confirm(`Delete this document?`)) return
    try {
      await documentsAPI.delete(docKey)
      loadDocuments()
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <div className="page-documents">
      <div className="page-header">
        <h1>📄 JSON Documents</h1>
        <button className="btn btn-primary" onClick={() => { resetForm(); setShowForm(true) }}>
          + New Document
        </button>
      </div>

      <p className="page-description">
        Store and retrieve JSON documents in PostgreSQL using JSONB column type.
      </p>

      {error && <div className="alert alert-error">{error}</div>}

      {/* Create/Edit Form */}
      {showForm && (
        <div className="modal-overlay" onClick={resetForm}>
          <div className="modal modal-lg" onClick={e => e.stopPropagation()}>
            <div className="modal-header">
              <h2>{editingDoc ? 'Edit Document' : 'New Document'}</h2>
              <button className="btn-close" onClick={resetForm}>×</button>
            </div>
            <form onSubmit={handleSubmit} className="modal-form">
              <div className="form-group">
                <label>Document Key *</label>
                <input
                  value={formData.key}
                  onChange={e => setFormData(p => ({ ...p, key: e.target.value }))}
                  placeholder="e.g., user-preferences, config-v1"
                  required
                  disabled={!!editingDoc}
                />
              </div>
              <div className="form-group">
                <label>JSON Content *</label>
                <textarea
                  value={formData.content}
                  onChange={e => setFormData(p => ({ ...p, content: e.target.value }))}
                  placeholder='{"key": "value", "items": [1, 2, 3]}'
                  rows="12"
                  className="code-textarea"
                  required
                />
              </div>
              <div className="modal-actions">
                <button type="button" className="btn btn-outline" onClick={resetForm}>Cancel</button>
                <button type="submit" className="btn btn-primary">
                  {editingDoc ? 'Update' : 'Create'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* View Document Modal */}
      {viewingDoc && (
        <div className="modal-overlay" onClick={() => setViewingDoc(null)}>
          <div className="modal modal-lg" onClick={e => e.stopPropagation()}>
            <div className="modal-header">
              <h2>📄 {viewingDoc.document_key}</h2>
              <button className="btn-close" onClick={() => setViewingDoc(null)}>×</button>
            </div>
            <div className="modal-body">
              <pre className="json-preview">
                {JSON.stringify(viewingDoc.data, null, 2)}
              </pre>
            </div>
          </div>
        </div>
      )}

      {/* Documents List */}
      {loading ? (
        <div className="loading">Loading documents...</div>
      ) : documents.length === 0 ? (
        <div className="empty-state">
          <span className="empty-icon">📄</span>
          <h3>No documents yet</h3>
          <p>Create your first JSON document!</p>
        </div>
      ) : (
        <div className="cards-grid">
          {documents.map(doc => (
            <div key={doc.document_key || doc.id} className="document-card">
              <div className="card-header">
                <h3>{doc.document_key}</h3>
                <span className="card-badge">{doc.category || 'JSON'}</span>
              </div>
              <pre className="card-preview">
                {doc.description || 'No description'}
              </pre>
              <div className="card-actions">
                <button className="btn btn-sm btn-outline" onClick={() => handleView(doc)}>View</button>
                <button className="btn btn-sm btn-outline" onClick={() => handleEdit(doc)}>Edit</button>
                <button className="btn btn-sm btn-danger" onClick={() => handleDelete(doc.document_key)}>Delete</button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

export default Documents
