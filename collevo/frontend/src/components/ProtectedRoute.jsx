import React from 'react';
import { Navigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

/**
 * ProtectedRoute — Wrapper component that redirects unauthenticated users to /login.
 *
 * Usage: <ProtectedRoute><SomePage /></ProtectedRoute>
 *
 * While the auth state is loading (checking localStorage), it shows a spinner.
 * Once loaded, if no user is found, it redirects to /login.
 */
function ProtectedRoute({ children }) {
  const { user, loading } = useAuth();

  // Show loading spinner while checking auth state
  if (loading) {
    return (
      <div className="loading-container">
        <div className="spinner"></div>
      </div>
    );
  }

  // If not authenticated, redirect to login page
  if (!user) {
    return <Navigate to="/login" replace />;
  }

  // User is authenticated — render the protected content
  return children;
}

export default ProtectedRoute;
