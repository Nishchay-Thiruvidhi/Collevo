import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import LoginPage from './pages/LoginPage';
import SignupPage from './pages/SignupPage';
import FeedPage from './pages/FeedPage';
import ProfilePage from './pages/ProfilePage';
import ConnectionsPage from './pages/ConnectionsPage';
import SearchPage from './pages/SearchPage';
import SuggestionsPage from './pages/SuggestionsPage';
import ProtectedRoute from './components/ProtectedRoute';
import Navbar from './components/Navbar';
import { useAuth } from './context/AuthContext';

/**
 * App.jsx — Root component with route definitions.
 * Protected routes require authentication; unauthenticated users are redirected to /login.
 */
function App() {
  const { user } = useAuth();

  return (
    <div className="app">
      {/* Only show navbar when logged in */}
      {user && <Navbar />}

      <div className={user ? 'main-content' : ''}>
        <Routes>
          {/* Public routes */}
          <Route path="/login" element={user ? <Navigate to="/" /> : <LoginPage />} />
          <Route path="/signup" element={user ? <Navigate to="/" /> : <SignupPage />} />

          {/* Protected routes — require auth */}
          <Route path="/" element={<ProtectedRoute><FeedPage /></ProtectedRoute>} />
          <Route path="/profile/:username" element={<ProtectedRoute><ProfilePage /></ProtectedRoute>} />
          <Route path="/connections" element={<ProtectedRoute><ConnectionsPage /></ProtectedRoute>} />
          <Route path="/search" element={<ProtectedRoute><SearchPage /></ProtectedRoute>} />
          <Route path="/explore" element={<ProtectedRoute><SuggestionsPage /></ProtectedRoute>} />

          {/* Catch-all: redirect to feed or login */}
          <Route path="*" element={<Navigate to={user ? '/' : '/login'} />} />
        </Routes>
      </div>
    </div>
  );
}

export default App;
