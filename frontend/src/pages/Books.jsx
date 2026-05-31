import { useState, useEffect } from 'react'
import { booksAPI } from '../services/api.js'

function Books() {
  // State management
  const [books, setBooks] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [search, setSearch] = useState('')
  const [showForm, setShowForm] = useState(false)
  const [editingBook, setEditingBook] = useState(null)
  const [formData, setFormData] = useState({
    title: '',
    author: '',
    isbn: '',
    published_year: '',
    category: '',
    description: ''
  })

  // Load books on component mount and when search changes
  useEffect(() => {
    loadBooks()
  }, [])

  const loadBooks = async (searchTerm = '') => {
    setLoading(true)
    setError('')
    try {
      const data = await booksAPI.getAll(searchTerm)
      setBooks(Array.isArray(data) ? data : data.books || data.items || [])
    } catch (err) {
      setError(err.message)
      setBooks([])
    } finally {
      setLoading(false)
    }
  }

  const handleSearch = (e) => {
    e.preventDefault()
    loadBooks(search)
  }

  const handleChange = (e) => {
    setFormData(prev => ({ ...prev, [e.target.name]: e.target.value }))
  }

  const resetForm = () => {
    setFormData({ title: '', author: '', isbn: '', published_year: '', category: '', description: '' })
    setEditingBook(null)
    setShowForm(false)
  }

  const handleEdit = (book) => {
    setFormData({
      title: book.title || '',
      author: book.author || '',
      isbn: book.isbn || '',
      published_year: book.published_year || '',
      category: book.category || '',
      description: book.description || ''
    })
    setEditingBook(book)
    setShowForm(true)
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    try {
      if (editingBook) {
        await booksAPI.update(editingBook.id, formData)
      } else {
        await booksAPI.create(formData)
      }
      resetForm()
      loadBooks(search)
    } catch (err) {
      setError(err.message)
    }
  }

  const handleDelete = async (id) => {
    if (!window.confirm('Are you sure you want to delete this book?')) return
    try {
      await booksAPI.delete(id)
      loadBooks(search)
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <div className="page-books">
      <div className="page-header">
        <h1>📚 Books Management</h1>
        <button 
          className="btn btn-primary"
          onClick={() => { resetForm(); setShowForm(true) }}
        >
          + Add Book
        </button>
      </div>

      {/* Search Bar */}
      <form onSubmit={handleSearch} className="search-bar">
        <input
          type="text"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Search books by title, author, or ISBN..."
          className="search-input"
        />
        <button type="submit" className="btn btn-secondary">Search</button>
      </form>

      {error && <div className="alert alert-error">{error}</div>}

      {/* Add/Edit Form Modal */}
      {showForm && (
        <div className="modal-overlay" onClick={() => resetForm()}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h2>{editingBook ? 'Edit Book' : 'Add New Book'}</h2>
              <button className="btn-close" onClick={resetForm}>×</button>
            </div>
            <form onSubmit={handleSubmit} className="modal-form">
              <div className="form-row">
                <div className="form-group">
                  <label>Title *</label>
                  <input name="title" value={formData.title} onChange={handleChange} required />
                </div>
                <div className="form-group">
                  <label>Author *</label>
                  <input name="author" value={formData.author} onChange={handleChange} required />
                </div>
              </div>
              <div className="form-row">
                <div className="form-group">
                  <label>ISBN</label>
                  <input name="isbn" value={formData.isbn} onChange={handleChange} />
                </div>
                <div className="form-group">
                  <label>Published Year</label>
                  <input name="published_year" type="number" value={formData.published_year} onChange={handleChange} />
                </div>
              </div>
              <div className="form-group">
                <label>Category</label>
                <input name="category" value={formData.category} onChange={handleChange} />
              </div>
              <div className="form-group">
                <label>Description</label>
                <textarea name="description" value={formData.description} onChange={handleChange} rows="3" />
              </div>
              <div className="modal-actions">
                <button type="button" className="btn btn-outline" onClick={resetForm}>Cancel</button>
                <button type="submit" className="btn btn-primary">
                  {editingBook ? 'Update Book' : 'Add Book'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Books Table */}
      {loading ? (
        <div className="loading">Loading books...</div>
      ) : books.length === 0 ? (
        <div className="empty-state">
          <span className="empty-icon">📚</span>
          <h3>No books found</h3>
          <p>Add your first book to get started!</p>
        </div>
      ) : (
        <div className="table-container">
          <table className="data-table">
            <thead>
              <tr>
                <th>Title</th>
                <th>Author</th>
                <th>ISBN</th>
                <th>Year</th>
                <th>Category</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {books.map(book => (
                <tr key={book.id}>
                  <td className="td-title">{book.title}</td>
                  <td>{book.author}</td>
                  <td><code>{book.isbn || '-'}</code></td>
                  <td>{book.published_year || '-'}</td>
                  <td><span className="badge">{book.category || '-'}</span></td>
                  <td className="td-actions">
                    <button className="btn btn-sm btn-outline" onClick={() => handleEdit(book)}>Edit</button>
                    <button className="btn btn-sm btn-danger" onClick={() => handleDelete(book.id)}>Delete</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}

export default Books
