import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import {
  getUserPosts,
  sendConnectionRequest,
  acceptConnectionRequest,
  rejectConnectionRequest,
  cancelConnectionRequest,
  removeConnection
} from '../api/api';
import PostCard from '../components/PostCard';
import { getInitials, getAvatarGradient } from '../utils';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

function ProfilePage() {
  const { username } = useParams();
  const { user: currentUser, updateUser } = useAuth();

  const [profileData, setProfileData] = useState(null);
  const [posts, setPosts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [actionLoading, setActionLoading] = useState(false);
  const [error, setError] = useState('');

  // Edit profile state
  const [isEditing, setIsEditing] = useState(false);
  const [editForm, setEditForm] = useState({
    name: '',
    programme: '',
    year: 1,
    bio: '',
    skills: ''
  });

  const isOwnProfile = currentUser?.username === username;

  const loadProfile = async () => {
    setLoading(true);
    setError('');
    try {
      const res = await fetch(`${API_BASE}/api/auth/user/${username}`, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('collevo_token')}`
        }
      });
      if (!res.ok) throw new Error('User not found');
      const data = await res.json();
      setProfileData(data);

      if (isOwnProfile) {
        setEditForm({
          name: data.user.name || '',
          programme: data.user.programme || '',
          year: data.user.year || 1,
          bio: data.user.bio || '',
          skills: data.user.skills || ''
        });
      }

      // Fetch user's posts
      const postRes = await getUserPosts(username);
      setPosts(postRes.posts || []);

      // Push to navigation stack
      await fetch(`${API_BASE}/api/navigation/push`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('collevo_token')}`
        },
        body: JSON.stringify({ page: `/profile/${username}` })
      }).catch(() => {});
    } catch (err) {
      setError(err.message || 'Failed to load profile');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadProfile();
  }, [username]);

  const handleConnectionAction = async (action) => {
    setActionLoading(true);
    try {
      if (action === 'connect') {
        await sendConnectionRequest(username);
      } else if (action === 'accept') {
        await acceptConnectionRequest(username);
      } else if (action === 'reject') {
        await rejectConnectionRequest(username);
      } else if (action === 'cancel') {
        await cancelConnectionRequest(username);
      } else if (action === 'remove') {
        if (!window.confirm(`Disconnect from ${profileData.user.name}?`)) return;
        await removeConnection(username);
      }
      await loadProfile();
    } catch (err) {
      alert(err.message || 'Action failed');
    } finally {
      setActionLoading(false);
    }
  };

  const handleSaveProfile = async (e) => {
    e.preventDefault();
    setActionLoading(true);
    try {
      const res = await fetch(`${API_BASE}/api/auth/profile`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('collevo_token')}`
        },
        body: JSON.stringify(editForm)
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Update failed');
      updateUser(data.user);
      setIsEditing(false);
      await loadProfile();
    } catch (err) {
      alert(err.message || 'Failed to update profile');
    } finally {
      setActionLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="page-container">
        <div className="card loading-card">
          <div className="spinner"></div>
          <p>Loading profile...</p>
        </div>
      </div>
    );
  }

  if (error || !profileData) {
    return (
      <div className="page-container">
        <div className="card empty-state">
          <h3>User Not Found</h3>
          <p>{error || "This student doesn't exist on Collevo."}</p>
          <Link to="/" className="btn btn-primary" style={{ marginTop: '1rem' }}>
            Back to Feed
          </Link>
        </div>
      </div>
    );
  }

  const { user, relationship_status, mutual_connections, degree_info } = profileData;

  return (
    <div className="page-container profile-container">
      {/* Profile Header Card */}
      <div className="profile-header-card card">
        <div className="profile-cover"></div>
        <div className="profile-details-row">
          <div className="avatar avatar-xl profile-avatar" style={{ background: getAvatarGradient(user.name) }}>{getInitials(user.name)}</div>

          <div className="profile-actions-top">
            {isOwnProfile ? (
              <button
                className="btn btn-outline-primary btn-sm"
                onClick={() => setIsEditing(!isEditing)}
              >
                {isEditing ? 'Cancel Edit' : 'Edit Profile'}
              </button>
            ) : (
              <div className="relationship-action">
                {relationship_status === 'none' && (
                  <button
                    className="btn btn-primary"
                    onClick={() => handleConnectionAction('connect')}
                    disabled={actionLoading}
                  >
                    + Connect
                  </button>
                )}
                {relationship_status === 'pending_outgoing' && (
                  <button
                    className="btn btn-secondary"
                    onClick={() => handleConnectionAction('cancel')}
                    disabled={actionLoading}
                  >
                    Request Sent (Cancel)
                  </button>
                )}
                {relationship_status === 'pending_incoming' && (
                  <div className="btn-group">
                    <button
                      className="btn btn-success"
                      onClick={() => handleConnectionAction('accept')}
                      disabled={actionLoading}
                    >
                      Accept Request
                    </button>
                    <button
                      className="btn btn-outline-danger"
                      onClick={() => handleConnectionAction('reject')}
                      disabled={actionLoading}
                    >
                      Reject
                    </button>
                  </div>
                )}
                {relationship_status === 'connected' && (
                  <div className="btn-group">
                    <span className="badge badge-success">✓ Connected</span>
                    <button
                      className="btn btn-outline-danger btn-sm"
                      onClick={() => handleConnectionAction('remove')}
                      disabled={actionLoading}
                    >
                      Remove
                    </button>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>

        <div className="profile-main-info">
          <h2 className="profile-name">{user.name}</h2>
          <p className="profile-username">@{user.username}</p>
          <p className="profile-programme">
            {user.programme} {user.year ? `• Year ${user.year}` : ''} • Chanakya University
          </p>

          {user.bio && <p className="profile-bio">{user.bio}</p>}

          {user.skills && (
            <div className="profile-skills">
              <span className="skills-heading">Skills & Technologies:</span>
              <div className="skills-tags">
                {user.skills.split(',').map((skill, idx) => (
                  <span key={idx} className="badge badge-primary">
                    {skill.trim()}
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Graph & BFS Degree Banner */}
        {!isOwnProfile && degree_info && (
          <div className="dsa-degree-box">
            <div className="degree-header">
              <span className="degree-icon">🔗</span>
              <div>
                <strong>Connection Degree: </strong>
                <span className="degree-badge">
                  {degree_info.degree !== null ? `${degree_info.label} Degree Connection` : 'Not Connected'}
                </span>
              </div>
            </div>
            {degree_info.path && degree_info.path.length > 0 && (
              <div className="degree-path-chain">
                <span className="chain-label">Connection Path:</span>
                <div className="chain-nodes">
                  {degree_info.path.map((nodeUser, i) => (
                    <React.Fragment key={nodeUser}>
                      <Link to={`/profile/${nodeUser}`} className={`chain-node ${nodeUser === currentUser?.username ? 'self-node' : ''}`}>
                        @{nodeUser}
                      </Link>
                      {i < degree_info.path.length - 1 && <span className="chain-arrow"> ➔ </span>}
                    </React.Fragment>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {/* Mutual Connections */}
        {!isOwnProfile && mutual_connections && mutual_connections.length > 0 && (
          <div className="mutual-connections-section">
            <span className="mutual-title">
              {mutual_connections.length} Mutual Connection{mutual_connections.length !== 1 ? 's' : ''}:
            </span>
            <div className="mutual-avatars">
              {mutual_connections.map((m) => (
                <Link key={m.username} to={`/profile/${m.username}`} className="mutual-pill" title={m.name}>
                  <div className="avatar avatar-xs">{getInitials(m.name)}</div>
                  <span>{m.name}</span>
                </Link>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Edit Form Modal/Section */}
      {isOwnProfile && isEditing && (
        <div className="card edit-profile-card">
          <h3>Edit Profile</h3>
          <form onSubmit={handleSaveProfile} className="auth-form">
            <div className="form-group">
              <label>Full Name</label>
              <input
                type="text"
                className="input"
                value={editForm.name}
                onChange={(e) => setEditForm({ ...editForm, name: e.target.value })}
                required
              />
            </div>
            <div className="form-row">
              <div className="form-group">
                <label>Programme</label>
                <input
                  type="text"
                  className="input"
                  value={editForm.programme}
                  onChange={(e) => setEditForm({ ...editForm, programme: e.target.value })}
                />
              </div>
              <div className="form-group">
                <label>Year</label>
                <input
                  type="number"
                  min={1}
                  max={5}
                  className="input"
                  value={editForm.year}
                  onChange={(e) => setEditForm({ ...editForm, year: parseInt(e.target.value) || 1 })}
                />
              </div>
            </div>
            <div className="form-group">
              <label>Bio</label>
              <textarea
                className="input textarea"
                rows={2}
                value={editForm.bio}
                onChange={(e) => setEditForm({ ...editForm, bio: e.target.value })}
              />
            </div>
            <div className="form-group">
              <label>Skills (comma separated)</label>
              <input
                type="text"
                className="input"
                value={editForm.skills}
                onChange={(e) => setEditForm({ ...editForm, skills: e.target.value })}
              />
            </div>
            <div className="form-actions">
              <button type="submit" className="btn btn-primary" disabled={actionLoading}>
                Save Changes
              </button>
              <button type="button" className="btn btn-secondary" onClick={() => setIsEditing(false)}>
                Cancel
              </button>
            </div>
          </form>
        </div>
      )}

      {/* User's Posts Section */}
      <div className="profile-posts-section">
        <h3 className="section-title">Posts by {user.name} ({posts.length})</h3>
        {posts.length === 0 ? (
          <div className="card empty-state">
            <p>No posts published yet.</p>
          </div>
        ) : (
          <div className="posts-list">
            {posts.map((post) => (
              <PostCard key={post.id} post={post} onPostUpdated={loadProfile} />
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

export default ProfilePage;
