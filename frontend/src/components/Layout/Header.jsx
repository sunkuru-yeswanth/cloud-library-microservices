import { useAuth } from '../../context/AuthContext.jsx'

function Header() {
  const { user, logout } = useAuth()

  return (
    <header className="app-header">
      <div className="header-left">
        <h2 className="page-title">Welcome back!</h2>
      </div>
      <div className="header-right">
        <div className="user-info">
          <div className="user-avatar">
            {user?.name?.charAt(0).toUpperCase() || 'U'}
          </div>
          <div className="user-details">
            <span className="user-name">{user?.name || 'User'}</span>
            <span className="user-role">{user?.role || 'member'}</span>
          </div>
        </div>
        <button onClick={logout} className="btn btn-outline btn-sm">
          Logout
        </button>
      </div>
    </header>
  )
}

export default Header
