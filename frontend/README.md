# Cloud Library Frontend

A beautiful React frontend for the Cloud Library Microservices project.

## Quick Start

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:3000 in your browser.

## Tech Stack

- **React 18** - UI library
- **React Router v6** - Page navigation
- **Vite** - Build tool (fast!)
- **Context API** - State management (no Redux needed)
- **Fetch API** - HTTP requests (no axios needed)
- **Pure CSS** - Custom design system

## Project Structure

```
frontend/
├── public/              → Static files
├── src/
│   ├── components/      → Reusable UI components
│   │   └── Layout/      → Sidebar, Header, Layout wrapper
│   ├── context/         → React Context (global state)
│   │   └── AuthContext  → Login/logout/user state
│   ├── pages/           → Page components (one per route)
│   │   ├── Login        → Sign in page
│   │   ├── Register     → Create account page
│   │   ├── Dashboard    → Overview with stats
│   │   ├── Books        → Full CRUD for books
│   │   ├── Documents    → JSON document management
│   │   ├── FileStorage  → S3 file upload/download
│   │   └── JsonStorage  → S3 JSON data storage
│   ├── services/        → API communication layer
│   │   └── api.js       → All backend API calls
│   ├── App.jsx          → Routes and protected pages
│   ├── main.jsx         → App entry point
│   └── index.css        → Complete stylesheet
├── index.html           → HTML template
├── vite.config.js       → Vite configuration with proxy
└── package.json         → Dependencies
```
