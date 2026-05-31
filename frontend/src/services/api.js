// ============================================================
// API Service - Handles all HTTP requests to the backend
// ============================================================
// This file acts as the bridge between frontend and backend.
// All API calls go through here so we have ONE place to manage:
//   - Base URL
//   - Auth headers (JWT token)
//   - Error handling
// ============================================================

const API_BASE = '/api'

// Helper: Get token from localStorage
function getToken() {
  return localStorage.getItem('token')
}

// Helper: Build headers with optional auth
function getHeaders(includeAuth = true, isJson = true) {
  const headers = {}
  if (isJson) headers['Content-Type'] = 'application/json'
  if (includeAuth) {
    const token = getToken()
    if (token) headers['Authorization'] = `Bearer ${token}`
  }
  return headers
}

// Helper: Handle response and errors
async function handleResponse(response) {
  if (response.status === 401) {
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    window.location.href = '/login'
    throw new Error('Session expired. Please login again.')
  }
  
  // Handle 204 No Content (e.g., successful deletes)
  if (response.status === 204 || response.headers.get('content-length') === '0') {
    if (!response.ok) throw new Error(`Error: ${response.status}`)
    return null
  }

  const data = await response.json().catch(() => null)
  
  if (!response.ok) {
    const message = data?.detail || data?.message || `Error: ${response.status}`
    throw new Error(message)
  }
  
  return data
}

// ============================================================
// AUTH API - Login, Register, Token management
// ============================================================
export const authAPI = {
  async login(email, password) {
    const response = await fetch(`${API_BASE}/auth/login`, {
      method: 'POST',
      headers: getHeaders(false),
      body: JSON.stringify({ email, password })
    })
    return handleResponse(response)
  },

  async register(userData) {
    const response = await fetch(`${API_BASE}/auth/register`, {
      method: 'POST',
      headers: getHeaders(false),
      body: JSON.stringify({
        email: userData.email,
        username: userData.email.split('@')[0],
        password: userData.password,
        full_name: userData.name
      })
    })
    return handleResponse(response)
  },

  async getProfile() {
    const response = await fetch(`${API_BASE}/auth/verify`, {
      headers: getHeaders()
    })
    return handleResponse(response)
  },

  async refreshToken() {
    const response = await fetch(`${API_BASE}/auth/refresh`, {
      method: 'POST',
      headers: getHeaders()
    })
    return handleResponse(response)
  }
}

// ============================================================
// BOOKS API - CRUD operations for books
// ============================================================
export const booksAPI = {
  async getAll(search = '', skip = 0, limit = 20) {
    const params = new URLSearchParams({ skip, limit })
    if (search) params.append('search', search)
    const response = await fetch(`${API_BASE}/data/books/?${params}`, {
      headers: getHeaders()
    })
    return handleResponse(response)
  },

  async getById(id) {
    const response = await fetch(`${API_BASE}/data/books/${id}`, {
      headers: getHeaders()
    })
    return handleResponse(response)
  },

  async create(bookData) {
    const response = await fetch(`${API_BASE}/data/books/`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify(bookData)
    })
    return handleResponse(response)
  },

  async update(id, bookData) {
    const response = await fetch(`${API_BASE}/data/books/${id}`, {
      method: 'PUT',
      headers: getHeaders(),
      body: JSON.stringify(bookData)
    })
    return handleResponse(response)
  },

  async delete(id) {
    const response = await fetch(`${API_BASE}/data/books/${id}`, {
      method: 'DELETE',
      headers: getHeaders()
    })
    return handleResponse(response)
  }
}

// ============================================================
// DOCUMENTS API - JSON document storage in PostgreSQL
// ============================================================
export const documentsAPI = {
  async getAll(skip = 0, limit = 20) {
    const params = new URLSearchParams({ skip, limit })
    const response = await fetch(`${API_BASE}/data/documents/?${params}`, {
      headers: getHeaders()
    })
    return handleResponse(response)
  },

  async getByKey(key) {
    const response = await fetch(`${API_BASE}/data/documents/key/${key}`, {
      headers: getHeaders()
    })
    return handleResponse(response)
  },

  async getById(id) {
    const response = await fetch(`${API_BASE}/data/documents/${id}`, {
      headers: getHeaders()
    })
    return handleResponse(response)
  },

  async create(key, content) {
    const response = await fetch(`${API_BASE}/data/documents/`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify({ document_key: key, data: content })
    })
    return handleResponse(response)
  },

  async update(key, content) {
    const response = await fetch(`${API_BASE}/data/documents/key/${key}`, {
      method: 'PUT',
      headers: getHeaders(),
      body: JSON.stringify({ data: content })
    })
    return handleResponse(response)
  },

  async delete(key) {
    const response = await fetch(`${API_BASE}/data/documents/key/${key}`, {
      method: 'DELETE',
      headers: getHeaders()
    })
    return handleResponse(response)
  }
}

// ============================================================
// FILE STORAGE API - S3 file upload/download
// ============================================================
export const filesAPI = {
  async list() {
    const response = await fetch(`${API_BASE}/storage/files/list`, {
      headers: getHeaders()
    })
    return handleResponse(response)
  },

  async upload(file) {
    const formData = new FormData()
    formData.append('file', file)
    const response = await fetch(`${API_BASE}/storage/files/upload`, {
      method: 'POST',
      headers: { 'Authorization': `Bearer ${getToken()}` },
      body: formData
    })
    return handleResponse(response)
  },

  async download(filename) {
    const response = await fetch(`${API_BASE}/storage/files/download/${filename}`, {
      headers: getHeaders()
    })
    if (!response.ok) throw new Error('Download failed')
    return response.blob()
  },

  async delete(filename) {
    const response = await fetch(`${API_BASE}/storage/files/${filename}`, {
      method: 'DELETE',
      headers: getHeaders()
    })
    return handleResponse(response)
  },

  async getPresignedUrl(filename) {
    const response = await fetch(`${API_BASE}/storage/files/presigned/${filename}`, {
      headers: getHeaders()
    })
    return handleResponse(response)
  }
}

// ============================================================
// JSON STORAGE API - S3-based JSON storage
// ============================================================
export const jsonStorageAPI = {
  async list() {
    const response = await fetch(`${API_BASE}/storage/json/list`, {
      headers: getHeaders()
    })
    return handleResponse(response)
  },

  async get(key) {
    const response = await fetch(`${API_BASE}/storage/json/retrieve/${key}`, {
      headers: getHeaders()
    })
    return handleResponse(response)
  },

  async store(key, data) {
    const response = await fetch(`${API_BASE}/storage/json/store`, {
      method: 'POST',
      headers: getHeaders(),
      body: JSON.stringify({ key, data })
    })
    return handleResponse(response)
  },

  async delete(key) {
    const response = await fetch(`${API_BASE}/storage/json/${key}`, {
      method: 'DELETE',
      headers: getHeaders()
    })
    return handleResponse(response)
  }
}
