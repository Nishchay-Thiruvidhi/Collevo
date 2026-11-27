import React, { useState, useEffect } from 'react';
import { useSearchParams } from 'react-router-dom';
import { searchUsers, sendConnectionRequest } from '../api/api';
import UserCard from '../components/UserCard';

function SearchPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const initialQuery = searchParams.get('q') || '';

  const [query, setQuery] = useState(initialQuery);
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [actionLoading, setActionLoading] = useState(false);

  useEffect(() => {
    const q = searchParams.get('q');
    if (q !== null && q !== query) {
      setQuery(q);
    }
  }, [searchParams]);

  // Live prefix search as-you-type
  useEffect(() => {
    if (!query.trim()) {
      setResults([]);
      return;
    }

    const timer = setTimeout(async () => {
      setLoading(true);
      try {
        const data = await searchUsers(query.trim());
        setResults(data.results || []);
      } catch (err) {
        console.error('Search error:', err);
      } finally {
        setLoading(false);
      }
    }, 150); // slight debounce for smooth typing

    return () => clearTimeout(timer);
  }, [query]);

  const handleInputChange = (e) => {
    const val = e.target.value;
    setQuery(val);
    setSearchParams(val ? { q: val } : {});
  };

  const handleConnect = async (targetUsername) => {
    setActionLoading(true);
    try {
      await sendConnectionRequest(targetUsername);
      alert(`Connection request sent to @${targetUsername}!`);
    } catch (err) {
      alert(err.message || 'Failed to send request');
    } finally {
      setActionLoading(false);
    }
  };

  return (
    <div className="page-container">
      {/* Search Header */}
      <div className="card page-header-card">
        <h2 className="page-title">Search Students</h2>
        <p className="page-subtitle">
          Find classmates across Chanakya University with real-time prefix search.
        </p>

        <div className="search-input-wrapper">
          <input
            type="text"
            className="input search-input-large"
            placeholder="Type a name or username (e.g. 'aar' or 'div')..."
            value={query}
            onChange={handleInputChange}
            autoFocus
          />
        </div>
      </div>

      {/* Results Section */}
      <div className="search-results-section">
        {loading && (
          <div className="card loading-card">
            <div className="spinner"></div>
            <p>Searching prefix tree...</p>
          </div>
        )}

        {!loading && query.trim() && results.length === 0 && (
          <div className="card empty-state">
            <span className="empty-icon">🔎</span>
            <h3>No students found</h3>
            <p>No student with name or username starting with "{query}" was found.</p>
          </div>
        )}

        {!loading && results.length > 0 && (
          <div>
            <h3 className="section-title">Students Found ({results.length})</h3>
            <div className="cards-grid">
              {results.map((u) => (
                <UserCard
                  key={u.username}
                  user={u}
                  actionType="connect"
                  onAction={handleConnect}
                  actionLoading={actionLoading}
                />
              ))}
            </div>
          </div>
        )}

        {!query.trim() && (
          <div className="card search-placeholder">
            <h4>Discover Classmates</h4>
            <p>
              Type any name or username above to find classmates and researchers across all schools at Chanakya University.
            </p>
          </div>
        )}
      </div>
    </div>
  );
}

export default SearchPage;
