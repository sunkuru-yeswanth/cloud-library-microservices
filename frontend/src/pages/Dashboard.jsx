import { useState, useEffect } from 'react'
import { useAuth } from '../context/AuthContext.jsx'
import { booksAPI, documentsAPI, filesAPI } from '../services/api.js'

function Dashboard() {
  const { user } = useAuth()
  const [stats, setStats] = useState({
    books: 0,
    documents: 0,
    files: 0
  })
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadStats()
  }, [])

  const loadStats = async () => {
    try {
      const [books, docs, files] = await Promise.allSettled([
        booksAPI.getAll('', 0, 100),
        documentsAPI.getAll(0, 100),
        filesAPI.list()
      ])
      
      setStats({
        books: books.status === 'fulfilled' ? (books.value?.total || books.value?.length || 0) : 0,
        documents: docs.status === 'fulfilled' ? (docs.value?.total || docs.value?.length || 0) : 0,
        files: files.status === 'fulfilled' ? (files.value?.total || files.value?.length || 0) : 0
      })
    } catch (err) {
      console.error('Failed to load stats:', err)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="dashboard">
      <div className="welcome-banner">
        <div className="welcome-text">
          <h1>Hello, {user?.name || 'User'}! 👋</h1>
          <p>Welcome to Cloud Library Management System</p>
          <span className="role-badge">{user?.role || 'member'}</span>
        </div>
      </div>

      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-icon">📚</div>
          <div className="stat-info">
            <h3>{loading ? '...' : stats.books}</h3>
            <p>Books</p>
          </div>
        </div>
        <div className="stat-card">
          <div className="stat-icon">📄</div>
          <div className="stat-info">
            <h3>{loading ? '...' : stats.documents}</h3>
            <p>Documents</p>
          </div>
        </div>
        <div className="stat-card">
          <div className="stat-icon">☁️</div>
          <div className="stat-info">
            <h3>{loading ? '...' : stats.files}</h3>
            <p>Files in S3</p>
          </div>
        </div>
        <div className="stat-card">
          <div className="stat-icon">🔐</div>
          <div className="stat-info">
            <h3>Active</h3>
            <p>Auth Status</p>
          </div>
        </div>
      </div>

      <div className="quick-actions">
        <h2>Quick Actions</h2>
        <div className="actions-grid">
          <a href="/books" className="action-card">
            <span>📚</span>
            <h4>Manage Books</h4>
            <p>Add, edit, or remove books</p>
          </a>
          <a href="/documents" className="action-card">
            <span>📄</span>
            <h4>JSON Documents</h4>
            <p>Store and retrieve JSON data</p>
          </a>
          <a href="/files" className="action-card">
            <span>☁️</span>
            <h4>File Storage</h4>
            <p>Upload files to S3</p>
          </a>
          <a href="/json-storage" className="action-card">
            <span>🗃️</span>
            <h4>S3 JSON Store</h4>
            <p>JSON data in S3 buckets</p>
          </a>
        </div>
      </div>
    </div>
  )
}

export default Dashboard
