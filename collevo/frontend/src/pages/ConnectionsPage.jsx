import React, { useState, useEffect } from 'react';
import {
  getMyConnections,
  getPendingRequests,
  getSentRequests,
  acceptConnectionRequest,
  rejectConnectionRequest,
  cancelConnectionRequest,
  removeConnection
} from '../api/api';
import UserCard from '../components/UserCard';

function ConnectionsPage() {
  const [activeTab, setActiveTab] = useState('connections'); // 'connections', 'pending', 'sent'
  const [connections, setConnections] = useState([]);
  const [pendingRequests, setPendingRequests] = useState([]);
  const [sentRequests, setSentRequests] = useState([]);
  const [loading, setLoading] = useState(true);
  const [actionLoading, setActionLoading] = useState(false);

  const loadAll = async () => {
    setLoading(true);
    try {
      const [connData, pendingData, sentData] = await Promise.all([
        getMyConnections(),
        getPendingRequests(),
        getSentRequests()
      ]);
      setConnections(connData.connections || []);
      setPendingRequests(pendingData.requests || []);
      setSentRequests(sentData.requests || []);
    } catch (err) {
      console.error('Failed to load connection data:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAll();
  }, []);

  const handleAction = async (targetUsername, action) => {
    setActionLoading(true);
    try {
      if (action === 'accept') {
        await acceptConnectionRequest(targetUsername);
      } else if (action === 'reject') {
        await rejectConnectionRequest(targetUsername);
      } else if (action === 'cancel') {
        await cancelConnectionRequest(targetUsername);
      } else if (action === 'remove') {
        if (!window.confirm(`Disconnect from @${targetUsername}?`)) return;
        await removeConnection(targetUsername);
      }
      await loadAll();
    } catch (err) {
      alert(err.message || 'Action failed');
    } finally {
      setActionLoading(false);
    }
  };

  return (
    <div className="page-container">
      <div className="card page-header-card">
        <h2 className="page-title">Network & Connections</h2>
        <p className="page-subtitle">
          Manage your Chanakya University connections, incoming requests, and sent invites.
        </p>

        {/* Tab Switcher */}
        <div className="tabs">
          <button
            className={`tab-btn ${activeTab === 'connections' ? 'active' : ''}`}
            onClick={() => setActiveTab('connections')}
          >
            My Connections ({connections.length})
          </button>
          <button
            className={`tab-btn ${activeTab === 'pending' ? 'active' : ''}`}
            onClick={() => setActiveTab('pending')}
          >
            Pending Requests ({pendingRequests.length})
            {pendingRequests.length > 0 && <span className="tab-badge">{pendingRequests.length}</span>}
          </button>
          <button
            className={`tab-btn ${activeTab === 'sent' ? 'active' : ''}`}
            onClick={() => setActiveTab('sent')}
          >
            Sent Requests ({sentRequests.length})
          </button>
        </div>
      </div>

      {loading ? (
        <div className="card loading-card">
          <div className="spinner"></div>
          <p>Loading your network...</p>
        </div>
      ) : (
        <div className="tab-content">
          {/* TAB 1: My Connections */}
          {activeTab === 'connections' && (
            connections.length === 0 ? (
              <div className="card empty-state">
                <span className="empty-icon">👥</span>
                <h3>No connections yet</h3>
                <p>You haven't connected with any students yet. Explore suggested classmates!</p>
              </div>
            ) : (
              <div className="cards-grid">
                {connections.map((u) => (
                  <UserCard
                    key={u.username}
                    user={u}
                    actionType="connected"
                    onAction={handleAction}
                    actionLoading={actionLoading}
                  />
                ))}
              </div>
            )
          )}

          {/* TAB 2: Pending Requests */}
          {activeTab === 'pending' && (
            pendingRequests.length === 0 ? (
              <div className="card empty-state">
                <span className="empty-icon">📥</span>
                <h3>No pending requests</h3>
                <p>When someone wants to connect with you, their request will appear here.</p>
              </div>
            ) : (
              <div className="cards-grid">
                {pendingRequests.map((u) => (
                  <UserCard
                    key={u.username}
                    user={u}
                    actionType="pending_incoming"
                    onAction={handleAction}
                    actionLoading={actionLoading}
                  />
                ))}
              </div>
            )
          )}

          {/* TAB 3: Sent Requests */}
          {activeTab === 'sent' && (
            sentRequests.length === 0 ? (
              <div className="card empty-state">
                <span className="empty-icon">📤</span>
                <h3>No pending sent requests</h3>
                <p>You have no outgoing connection requests pending acceptance.</p>
              </div>
            ) : (
              <div className="cards-grid">
                {sentRequests.map((u) => (
                  <UserCard
                    key={u.username}
                    user={u}
                    actionType="pending_outgoing"
                    onAction={handleAction}
                    actionLoading={actionLoading}
                  />
                ))}
              </div>
            )
          )}
        </div>
      )}
    </div>
  );
}

export default ConnectionsPage;
