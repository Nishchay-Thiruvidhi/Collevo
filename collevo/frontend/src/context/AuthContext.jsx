import React, { createContext, useContext, useState, useEffect } from 'react';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

/**
 * AuthContext — Provides authentication state across the app.
 *
 * Stores the JWT token and current user object in React state + localStorage.
 * Any component can call useAuth() to get { user, token, login, signup, logout, loading }.
 */
const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(null);
  const [loading, setLoading] = useState(true); // true while checking stored token

  // On mount, check if we have a stored token and validate it
  useEffect(() => {
    const storedToken = localStorage.getItem('collevo_token');
    const storedUser = localStorage.getItem('collevo_user');

    if (storedToken && storedUser) {
      setToken(storedToken);
      setUser(JSON.parse(storedUser));
    }
    setLoading(false);
  }, []);

  /**
   * login — Authenticates the user and stores token + user info.
   * Returns the user object on success, throws on failure.
   */
  const login = async (username, password) => {
    const res = await fetch(`${API_BASE}/api/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, password }),
    });

    const data = await res.json();

    if (!res.ok) {
      throw new Error(data.detail || 'Login failed');
    }

    // Store token and user in localStorage for persistence across refreshes
    localStorage.setItem('collevo_token', data.token);
    localStorage.setItem('collevo_user', JSON.stringify(data.user));
    setToken(data.token);
    setUser(data.user);
    return data.user;
  };

  /**
   * signup — Registers a new user. Does NOT auto-login; caller should redirect to /login.
   */
  const signup = async (userData) => {
    const res = await fetch(`${API_BASE}/api/auth/signup`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(userData),
    });

    const data = await res.json();

    if (!res.ok) {
      throw new Error(data.detail || 'Signup failed');
    }

    return data;
  };

  /**
   * logout — Clears auth state and localStorage.
   */
  const logout = () => {
    localStorage.removeItem('collevo_token');
    localStorage.removeItem('collevo_user');
    setToken(null);
    setUser(null);
  };

  /**
   * updateUser — Updates the stored user object (e.g., after profile edit).
   */
  const updateUser = (updatedUser) => {
    localStorage.setItem('collevo_user', JSON.stringify(updatedUser));
    setUser(updatedUser);
  };

  return (
    <AuthContext.Provider value={{ user, token, login, signup, logout, updateUser, loading }}>
      {children}
    </AuthContext.Provider>
  );
}

/**
 * useAuth — Custom hook for consuming the AuthContext.
 * Usage: const { user, token, login, logout } = useAuth();
 */
export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}
