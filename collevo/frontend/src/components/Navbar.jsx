import React, { useState, useRef, useEffect } from 'react';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { getInitials, getAvatarGradient } from '../utils';

function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [searchQuery, setSearchQuery] = useState('');
  const [showDropdown, setShowDropdown] = useState(false);
  const dropdownRef = useRef(null);

  // Close dropdown when clicking outside
  useEffect(() => {
    function handleClickOutside(event) {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target)) {
        setShowDropdown(false);
      }
    }
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const handleSearch = (e) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      navigate(`/search?q=${encodeURIComponent(searchQuery.trim())}`);
    }
  };

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const isActive = (path) => location.pathname === path;

  return (
    <header className="navbar">
      <div className="navbar-inner">
        {/* Brand / Logo */}
        <div className="navbar-brand-section">
          <Link to="/" className="navbar-logo">
            <span className="logo-text">Collevo</span>
          </Link>
          <span className="univ-tag">Chanakya Univ</span>
        </div>

        {/* Global Live Search Bar */}
        <form className="navbar-search" onSubmit={handleSearch}>
          <input
            type="text"
            placeholder="Search students..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="navbar-search-input"
          />
        </form>

        {/* Navigation Items */}
        <nav className="navbar-nav">
          <Link to="/" className={`nav-pill ${isActive('/') ? 'active' : ''}`}>
            <span>Feed</span>
          </Link>

          <Link to="/connections" className={`nav-pill ${isActive('/connections') ? 'active' : ''}`}>
            <span>Network</span>
          </Link>

          <Link to="/explore" className={`nav-pill ${isActive('/explore') ? 'active' : ''}`}>
            <span>Discover</span>
          </Link>

          <Link to="/search" className={`nav-pill ${isActive('/search') ? 'active' : ''}`}>
            <span>Search</span>
          </Link>
        </nav>

        {/* User Profile & Direct Logout Button */}
        <div className="navbar-user-actions" ref={dropdownRef}>
          <Link
            to={`/profile/${user?.username}`}
            className="user-profile-badge"
            title="View Profile"
          >
            <div className="avatar avatar-sm" style={{ background: getAvatarGradient(user?.name) }}>{getInitials(user?.name)}</div>
            <div className="user-profile-meta">
              <span className="nav-user-name">{user?.name?.split(' ')[0]}</span>
              <span className="nav-user-handle">@{user?.username}</span>
            </div>
          </Link>

          {/* Prominent Direct Logout Button */}
          <button
            onClick={handleLogout}
            className="btn-logout"
            title="Sign out of Collevo"
          >
            <span>Sign Out</span>
            <span className="logout-icon">↪</span>
          </button>
        </div>
      </div>
    </header>
  );
}

export default Navbar;
