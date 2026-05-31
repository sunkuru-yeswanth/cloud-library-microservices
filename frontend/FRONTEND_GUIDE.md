# Frontend Step-by-Step Guide
## Complete Beginner's Walkthrough

---

## Table of Contents
1. [What is This Frontend?](#1-what-is-this-frontend)
2. [How to Set It Up](#2-how-to-set-it-up)
3. [Understanding the Folder Structure](#3-understanding-the-folder-structure)
4. [React Concepts Used (Explained Simply)](#4-react-concepts-used)
5. [How Authentication Works](#5-how-authentication-works)
6. [How Pages Connect to Backend](#6-how-pages-connect-to-backend)
7. [Step-by-Step: What Happens When You Click](#7-step-by-step-flows)
8. [How to Add a New Page](#8-how-to-add-a-new-page)
9. [Styling System](#9-styling-system)
10. [Troubleshooting](#10-troubleshooting)

---

## 1. What is This Frontend?

This is a **React web application** that gives you a visual interface (UI) to interact with the Cloud Library backend services.

**Without frontend:** You'd have to use `curl` commands or Postman to call APIs.
**With frontend:** You click buttons, fill forms, and see results on screen!

```
┌─────────────────────────────────────────────────────────────┐
│  YOUR BROWSER (http://localhost:3000)                         │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │  React Frontend (This project!)                          │ │
│  │  - Shows login forms                                    │ │
│  │  - Displays books in a table                            │ │
│  │  - Lets you upload files                                │ │
│  └────────────────────┬────────────────────────────────────┘ │
└───────────────────────┼──────────────────────────────────────┘
                        │ HTTP Requests (fetch)
                        ▼
┌─────────────────────────────────────────────────────────────┐
│  API GATEWAY (http://localhost:8000)                          │
│  Routes requests to the correct microservice                 │
└─────────────────────────────────────────────────────────────┘
                        │
            ┌───────────┼───────────┐
            ▼           ▼           ▼
      Auth Service  Data Service  Storage Service
      (port 8001)   (port 8002)   (port 8003)
```

---

## 2. How to Set It Up

### Prerequisites
- **Node.js** (version 18 or higher) - [Download here](https://nodejs.org)
- **Backend services running** (see main project README)

### Installation Steps

```bash
# Step 1: Navigate to frontend folder
cd cloud_library_microservices/frontend

# Step 2: Install all packages (reads package.json)
npm install

# Step 3: Start the development server
npm run dev
```

After `npm run dev`, you'll see:
```
  VITE v5.3.1  ready in 300 ms

  ➜  Local:   http://localhost:3000/
  ➜  Network: http://192.168.1.x:3000/
```

Open **http://localhost:3000** in your browser!

### What does `npm install` do?
It reads `package.json`, downloads all listed packages (react, react-router-dom, vite) into a `node_modules/` folder.

### What does `npm run dev` do?
It starts Vite's development server which:
- Serves your React app at port 3000
- Proxies `/api/*` requests to your backend at port 8000
- Auto-refreshes when you edit code (Hot Module Replacement)

---

## 3. Understanding the Folder Structure

```
frontend/
├── public/                  ← Static files (favicon, images)
│   └── vite.svg            ← App icon
│
├── src/                     ← ALL your code lives here
│   ├── main.jsx            ← THE STARTING POINT (entry file)
│   ├── App.jsx             ← Defines all routes/pages
│   ├── index.css           ← All styling
│   │
│   ├── context/            ← Global state (like a shared brain)
│   │   └── AuthContext.jsx ← Knows: who is logged in?
│   │
│   ├── services/           ← Talks to the backend
│   │   └── api.js          ← Functions: login(), getBooks(), etc.
│   │
│   ├── components/         ← Reusable UI pieces
│   │   └── Layout/
│   │       ├── Layout.jsx  ← Page wrapper (sidebar + header + content)
│   │       ├── Sidebar.jsx ← Left navigation menu
│   │       └── Header.jsx  ← Top bar with user info
│   │
│   └── pages/              ← One file per page
│       ├── Login.jsx       ← /login
│       ├── Register.jsx    ← /register
│       ├── Dashboard.jsx   ← / (home)
│       ├── Books.jsx       ← /books
│       ├── Documents.jsx   ← /documents
│       ├── FileStorage.jsx ← /files
│       └── JsonStorage.jsx ← /json-storage
│
├── index.html              ← HTML template (loads main.jsx)
├── vite.config.js          ← Build tool config
└── package.json            ← List of dependencies
```

### How files connect (the loading order):

```
1. Browser loads index.html
2. index.html has: <script src="/src/main.jsx">
3. main.jsx renders <App /> inside <AuthProvider>
4. App.jsx checks: is user logged in?
   - NO  → show Login page
   - YES → show Layout with the current page inside
5. Layout.jsx shows: Sidebar + Header + <Outlet/> (current page)
```

---

## 4. React Concepts Used

### Concept 1: Components (Building Blocks)

A component is just a **function that returns HTML-like code (JSX)**.

```jsx
// This IS a React component:
function Welcome() {
  return <h1>Hello!</h1>
}

// Use it like an HTML tag:
<Welcome />
```

Every file in `/pages` and `/components` is a component!

---

### Concept 2: useState (Remember Things)

`useState` lets a component **remember data** between renders.

```jsx
function Counter() {
  // Declare state: [currentValue, functionToChangeIt] = useState(initialValue)
  const [count, setCount] = useState(0)

  return (
    <div>
      <p>You clicked {count} times</p>
      <button onClick={() => setCount(count + 1)}>
        Click me
      </button>
    </div>
  )
}
```

**In our app, we use it for:**
- `books` - list of books from the API
- `loading` - whether data is being fetched
- `error` - error messages to show
- `formData` - what the user typed in forms
- `showForm` - whether the modal is open

---

### Concept 3: useEffect (Do Something On Load)

`useEffect` runs code **when the component first appears** (or when something changes).

```jsx
function BooksList() {
  const [books, setBooks] = useState([])

  // This runs ONCE when the component loads:
  useEffect(() => {
    loadBooks()
  }, [])  // ← empty [] means "run once on mount"

  const loadBooks = async () => {
    const data = await booksAPI.getAll()
    setBooks(data)
  }

  return <div>{books.map(b => <p>{b.title}</p>)}</div>
}
```

**Think of it as:** "When this page loads, go fetch data from the backend"

---

### Concept 4: Context (Share Data Everywhere)

Context is like a **global variable** that any component can read.

```
WITHOUT Context:                    WITH Context:
App → passes user → Layout         App
  Layout → passes user → Header      ↕ AuthContext (user lives here)
    Header → uses user              Header → reads user directly
                                    Books → reads user directly
                                    Any component → reads user directly
```

We use it for authentication:
```jsx
// In ANY component, get user info:
const { user, logout } = useAuth()
```

---

### Concept 5: React Router (Page Navigation)

React Router lets you have **multiple pages** without page reloads.

```jsx
// In App.jsx:
<Routes>
  <Route path="/login" element={<Login />} />
  <Route path="/books" element={<Books />} />
</Routes>

// URL: /login → shows <Login /> component
// URL: /books → shows <Books /> component
```

Navigation without page reload:
```jsx
import { Link } from 'react-router-dom'
<Link to="/books">Go to Books</Link>
```

---

## 5. How Authentication Works

### The Flow (Step by Step):

```
1. User opens app → App checks localStorage for saved token
2. No token found → Redirect to /login page
3. User types email + password → clicks "Sign In"
4. Frontend sends POST /api/auth/login with credentials
5. Backend validates → returns JWT token
6. Frontend saves token in localStorage
7. Frontend saves user info in state (AuthContext)
8. App re-renders → user exists → show Dashboard
9. Every future API call includes: Authorization: Bearer <token>
10. On logout → remove token from localStorage → redirect to /login
```

### Where the code lives:

| Step | File | What it does |
|------|------|-------------|
| Check saved login | `AuthContext.jsx` line 32-37 | Reads localStorage on load |
| Login form | `Login.jsx` | Shows email/password inputs |
| Send credentials | `api.js` → `authAPI.login()` | POST to /api/auth/login |
| Save token | `AuthContext.jsx` → `login()` | localStorage.setItem('token') |
| Use token | `api.js` → `getHeaders()` | Adds Bearer token to all requests |
| Protected routes | `App.jsx` → `ProtectedRoute` | Redirects if no user |
| Logout | `AuthContext.jsx` → `logout()` | Clears localStorage + state |

### What is a JWT Token?

A JWT (JSON Web Token) is like a **digital ID card** that proves who you are:

```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.    ← Header (algorithm)
eyJzdWIiOiJ1c2VyQGVtYWlsLmNvbSIsInJvbGUi  ← Payload (your data)
OiJhZG1pbiIsImV4cCI6MTcxNzE4MDAwMH0.       
SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c ← Signature (proof)
```

---

## 6. How Pages Connect to Backend

### The Three-Layer Architecture:

```
┌─────────────────────────────────────────┐
│  PAGE (e.g., Books.jsx)                  │
│  - Shows UI to user                      │
│  - Handles button clicks                 │
│  - Manages local state                   │
│  - Calls API service functions           │
└──────────────────┬──────────────────────┘
                   │ calls
                   ▼
┌─────────────────────────────────────────┐
│  API SERVICE (services/api.js)           │
│  - Builds HTTP requests                  │
│  - Adds auth headers                     │
│  - Handles errors                        │
│  - Returns data to the page              │
└──────────────────┬──────────────────────┘
                   │ HTTP request
                   ▼
┌─────────────────────────────────────────┐
│  VITE PROXY (vite.config.js)             │
│  - Forwards /api/* to localhost:8000     │
│  - Prevents CORS errors                  │
└──────────────────┬──────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────┐
│  BACKEND (API Gateway → Services)        │
│  - Processes request                     │
│  - Returns JSON response                 │
└─────────────────────────────────────────┘
```

### Example: Loading Books

```
Books.jsx                api.js                    Backend
    │                        │                        │
    │ useEffect fires        │                        │
    │ calls loadBooks()      │                        │
    │───────────────────────>│                        │
    │                        │  GET /api/data/books   │
    │                        │  Header: Bearer token  │
    │                        │───────────────────────>│
    │                        │                        │ validates token
    │                        │                        │ queries PostgreSQL
    │                        │  200 OK [{...}, ...]   │
    │                        │<───────────────────────│
    │  returns book array    │                        │
    │<───────────────────────│                        │
    │                        │                        │
    │ setBooks(data)         │                        │
    │ React re-renders       │                        │
    │ Shows table with books │                        │
```

---

## 7. Step-by-Step Flows

### Flow 1: User Logs In

**What the user sees:** Login page → types email/password → clicks Sign In → Dashboard appears

**What happens in code:**

```
Step 1: User clicks "Sign In" button
        → Login.jsx handleSubmit(e) fires
        → e.preventDefault() stops page reload

Step 2: handleSubmit calls login(email, password)
        → This function comes from useAuth() hook
        → Which comes from AuthContext.jsx

Step 3: AuthContext login() calls authAPI.login()
        → api.js builds: POST /api/auth/login
        → Body: {"email": "...", "password": "..."}

Step 4: Vite proxy forwards to http://localhost:8000
        → API Gateway routes to Auth Service (port 8001)
        → Auth Service checks password hash
        → Returns: {"access_token": "eyJ...", "role": "admin"}

Step 5: AuthContext saves token to localStorage
        → Sets user state with email, role, name

Step 6: React re-renders App.jsx
        → user is no longer null
        → <Navigate to="/" replace /> triggers
        → Dashboard page loads!
```

---

### Flow 2: Creating a New Book

**What the user sees:** Clicks "+ Add Book" → fills form → clicks "Add Book" → book appears in table

```
Step 1: Click "+ Add Book" button
        → Books.jsx: setShowForm(true)
        → Modal overlay appears with form

Step 2: User fills: title, author, isbn, year, genre
        → Each keystroke: handleChange(e) updates formData state
        → React re-renders input with new value

Step 3: Click "Add Book" submit button
        → handleSubmit(e) fires
        → Calls booksAPI.create(formData)

Step 4: api.js create() builds request:
        → POST /api/data/books
        → Headers: Content-Type: application/json
                   Authorization: Bearer eyJ...
        → Body: {"title": "...", "author": "...", ...}

Step 5: Backend processes:
        → API Gateway → Data Service → validates with Pydantic
        → SQLAlchemy creates INSERT query
        → PostgreSQL stores the book
        → Returns: {"id": 1, "title": "...", ...}

Step 6: After success:
        → resetForm() closes modal
        → loadBooks() re-fetches all books
        → Table re-renders with new book!
```

---

### Flow 3: Uploading a File to S3

**What the user sees:** Drags file onto upload zone → file appears in list

```
Step 1: User drags file onto the dashed upload area
        → handleDrag (dragenter/dragover): setDragActive(true)
        → Zone gets blue border

Step 2: User drops file
        → handleDrop(e): reads e.dataTransfer.files[0]
        → Calls handleUpload(file)

Step 3: handleUpload sends to API:
        → Creates FormData object (for binary upload)
        → formData.append('file', file)
        → POST /api/storage/files/upload
        → Headers: Authorization only (no Content-Type for FormData!)

Step 4: Backend:
        → Storage Service receives multipart upload
        → Reads file bytes
        → Calls S3 client: s3.upload_file(bytes, filename)
        → S3 stores file in bucket
        → Lambda trigger fires (processes metadata)
        → Returns: {"filename": "report.pdf", "url": "..."}

Step 5: Frontend:
        → setUploading(false)
        → loadFiles() refreshes the list
        → New file appears with icon + name + size
```

---

### Flow 4: Viewing a JSON Document

```
Step 1: User clicks "View" on a document card
        → handleView(doc) sets viewingDoc state
        → Modal appears with JSON preview

Step 2: The modal shows:
        → Document key as title
        → JSON.stringify(doc.content, null, 2) - pretty printed
        → Syntax highlighted in dark theme

Step 3: User clicks outside modal (or × button)
        → setViewingDoc(null) closes it
```

---

## 8. How to Add a New Page

Want to add a new page (e.g., "Users" page)? Here's exactly what to do:

### Step 1: Create the page component

Create `src/pages/Users.jsx`:
```jsx
import { useState, useEffect } from 'react'

function Users() {
  const [users, setUsers] = useState([])

  return (
    <div>
      <h1>Users Page</h1>
      {/* Your UI here */}
    </div>
  )
}

export default Users
```

### Step 2: Add the route

In `src/App.jsx`, add:
```jsx
import Users from './pages/Users.jsx'

// Inside the <Route path="/" ...> group:
<Route path="users" element={<Users />} />
```

### Step 3: Add navigation link

In `src/components/Layout/Sidebar.jsx`, add to `navItems`:
```jsx
{ path: '/users', label: 'Users', icon: '👥' },
```

### Step 4: Add API functions (if needed)

In `src/services/api.js`, add:
```jsx
export const usersAPI = {
  async getAll() {
    const response = await fetch(`${API_BASE}/auth/users`, {
      headers: getHeaders()
    })
    return handleResponse(response)
  }
}
```

That's it! The new page is now accessible at `/users`.

---

## 9. Styling System

### CSS Variables (Design Tokens)

All colors and sizes are defined as CSS variables in `index.css`:

```css
:root {
  --primary: #6366f1;      /* Main brand color (indigo) */
  --success: #10b981;      /* Green for success */
  --danger: #ef4444;       /* Red for errors/delete */
  --bg: #f1f5f9;           /* Page background */
  --surface: #ffffff;      /* Card/panel background */
  --text: #1e293b;         /* Main text color */
  --text-light: #64748b;   /* Secondary text */
  --border: #e2e8f0;       /* Border color */
  --radius: 12px;          /* Card corner rounding */
}
```

To change the theme, just update these variables!

### Button Classes

```html
<button class="btn btn-primary">Blue action button</button>
<button class="btn btn-outline">Bordered button</button>
<button class="btn btn-danger">Red delete button</button>
<button class="btn btn-sm">Small button</button>
<button class="btn btn-full">Full-width button</button>
```

### Layout Classes

```html
<div class="page-header">  → Title + action button row
<div class="cards-grid">    → Auto-flowing card grid
<div class="table-container"> + <table class="data-table"> → Data table
<div class="modal-overlay"> → Modal popup backdrop
<div class="empty-state">   → "No items" placeholder
```

---

## 10. Troubleshooting

### "Cannot connect to backend"
→ Make sure backend services are running (docker-compose up)
→ Check that API Gateway is on port 8000
→ The Vite proxy in `vite.config.js` forwards `/api/*` to `localhost:8000`

### "401 Unauthorized on every request"
→ Your token may have expired
→ Click Logout and login again
→ Check that `localStorage.getItem('token')` returns a value (browser DevTools → Application → Local Storage)

### "CORS error"
→ The Vite proxy should handle this in development
→ If you see CORS errors, make sure you're accessing `localhost:3000` (not 8000)
→ In production, configure CORS on the backend

### "Module not found"
→ Run `npm install` again
→ Check import paths (case-sensitive on Linux!)

### "Page is blank"
→ Open browser DevTools (F12) → Console tab
→ Look for red error messages
→ Common: missing import, typo in component name

### Checking Network Requests
1. Open browser DevTools (F12)
2. Go to "Network" tab
3. Perform an action (e.g., load books)
4. Click on the request to see:
   - Request headers (is token there?)
   - Request body (what was sent)
   - Response (what came back)

---

## Summary: How It All Fits Together

```
┌─────────── FRONTEND (React) ────────────────────────────────────┐
│                                                                   │
│  main.jsx → wraps everything in AuthProvider + BrowserRouter     │
│      │                                                            │
│      ▼                                                            │
│  App.jsx → checks auth → routes to correct page                  │
│      │                                                            │
│      ├── /login → Login.jsx (form → authAPI.login → save token) │
│      ├── /register → Register.jsx (form → authAPI.register)     │
│      │                                                            │
│      └── / (protected) → Layout.jsx                              │
│              │                                                    │
│              ├── Sidebar.jsx (navigation links)                   │
│              ├── Header.jsx (user info + logout)                  │
│              │                                                    │
│              └── <Outlet/> → current page:                       │
│                  ├── Dashboard.jsx (stats + quick actions)        │
│                  ├── Books.jsx (CRUD table + modal forms)        │
│                  ├── Documents.jsx (JSON cards + editor)          │
│                  ├── FileStorage.jsx (drag-drop upload + list)   │
│                  └── JsonStorage.jsx (S3 JSON store/retrieve)    │
│                                                                   │
│  Every page calls functions from services/api.js                 │
│  api.js adds JWT token and sends HTTP requests                   │
│  Vite proxy forwards /api/* to backend at port 8000              │
│                                                                   │
└──────────────────────────────────────────────────────────────────┘
         │
         │ HTTP (fetch with JWT)
         ▼
┌─────── BACKEND (Python FastAPI) ────────────────────────────────┐
│  API Gateway (8000) → Auth (8001) / Data (8002) / Storage (8003)│
│  PostgreSQL + AWS S3 + Lambda                                    │
└──────────────────────────────────────────────────────────────────┘
```

---

## Key Files to Understand First

If you're new, read these files in this order:

1. **`src/main.jsx`** (10 lines) - See how the app starts
2. **`src/App.jsx`** (35 lines) - See all the routes
3. **`src/context/AuthContext.jsx`** (80 lines) - Understand auth state
4. **`src/services/api.js`** (200 lines) - See how backend is called
5. **`src/pages/Books.jsx`** (150 lines) - Full CRUD example
6. **`src/index.css`** - See all available styles

After understanding these 6 files, you understand the entire frontend!
