import React, { useState, useEffect } from 'react';
import { getSuggestions, sendConnectionRequest } from '../api/api';
import UserCard from '../components/UserCard';

function SuggestionsPage() {
  const [suggestions, setSuggestions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [actionLoading, setActionLoading] = useState(false);

  const loadSuggestions = async () => {
    setLoading(true);
    try {
      const data = await getSuggestions();
      setSuggestions(data.suggestions || []);
    } catch (err) {
      console.error('Failed to load suggestions:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadSuggestions();
  }, []);

  const handleConnect = async (targetUsername) => {
    setActionLoading(true);
    try {
      await sendConnectionRequest(targetUsername);
      alert(`Request sent to @${targetUsername}!`);
      // Remove from list
      setSuggestions((prev) => prev.filter((s) => s.user.username !== targetUsername));
    } catch (err) {
      alert(err.message || 'Could not send request');
    } finally {
      setActionLoading(false);
    }
  };

  return (
    <div className="page-container">
      <div className="card page-header-card">
        <h2 className="page-title">People You May Know</h2>
        <p className="page-subtitle">
          Recommended classmates ranked by mutual connections.
        </p>
      </div>

      {loading ? (
        <div className="card loading-card">
          <div className="spinner"></div>
          <p>Analyzing social graph connections...</p>
        </div>
      ) : suggestions.length === 0 ? (
        <div className="card empty-state">
          <span className="empty-icon">🌐</span>
          <h3>No suggestions right now</h3>
          <p>
            Connect with more classmates or search for your friends to help our graph
            algorithm discover people in your academic network!
          </p>
        </div>
      ) : (
        <div className="cards-grid">
          {suggestions.map((item) => (
            <UserCard
              key={item.user.username}
              user={item.user}
              actionType="connect"
              onAction={handleConnect}
              actionLoading={actionLoading}
              extraBadge={
                <span className="badge badge-primary">
                  {item.mutual_count} Mutual Friend{item.mutual_count !== 1 ? 's' : ''}
                </span>
              }
            />
          ))}
        </div>
      )}
    </div>
  );
}

export default SuggestionsPage;
