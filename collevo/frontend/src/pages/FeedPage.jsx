import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { getFeed, createPost, getSuggestions, sendConnectionRequest, getMyConnections } from '../api/api';
import PostCard from '../components/PostCard';
import { getInitials, getAvatarGradient } from '../utils';

function FeedPage() {
  const { user } = useAuth();
  const [posts, setPosts] = useState([]);
  const [suggestions, setSuggestions] = useState([]);
  const [connectionsCount, setConnectionsCount] = useState(0);
  const [newContent, setNewContent] = useState('');
  const [loading, setLoading] = useState(true);
  const [posting, setPosting] = useState(false);
  const [error, setError] = useState('');
  const [sendingReq, setSendingReq] = useState({});

  const loadData = async () => {
    try {
      const [feedData, suggData, myConns] = await Promise.all([
        getFeed(),
        getSuggestions().catch(() => ({ suggestions: [] })),
        getMyConnections().catch(() => ({ connections: [] }))
      ]);
      setPosts(feedData.feed || []);
      setSuggestions(suggData.suggestions || []);
      setConnectionsCount((myConns.connections || []).length);
    } catch (err) {
      console.error('Failed to load feed:', err);
      setError('Could not load feed. Make sure backend is running.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleCreatePost = async (e) => {
    e.preventDefault();
    if (!newContent.trim()) return;

    setPosting(true);
    try {
      await createPost(newContent.trim());
      setNewContent('');
      await loadData();
    } catch (err) {
      alert(err.message || 'Failed to publish post');
    } finally {
      setPosting(false);
    }
  };

  const handleConnect = async (username) => {
    setSendingReq((prev) => ({ ...prev, [username]: true }));
    try {
      await sendConnectionRequest(username);
      setSuggestions((prev) => prev.filter((s) => s.user.username !== username));
    } catch (err) {
      alert(err.message || 'Could not send request');
    } finally {
      setSendingReq((prev) => ({ ...prev, [username]: false }));
    }
  };

  return (
    <div className="campus-feed-layout">
      {/* Left / Main Stream */}
      <main className="stream-main">
        {/* Academic Community Hero Welcome Card */}
        <section className="campus-hero-banner">
          <div className="hero-text">
            <h2>Welcome back, {user?.name?.split(' ')[0]}</h2>
            <p>
              Connect with students, researchers, and project partners across <strong>all schools and disciplines</strong> at Chanakya University.
            </p>
          </div>
          <div className="hero-stats">
            <div className="stat-box">
              <span className="stat-number">{connectionsCount}</span>
              <span className="stat-label">Connections</span>
            </div>
            <div className="stat-box">
              <span className="stat-number">{posts.length}</span>
              <span className="stat-label">Network Posts</span>
            </div>
          </div>
        </section>

        {/* Create Post Box */}
        <section className="create-thought-box card">
          <div className="thought-box-header">
            <div className="avatar avatar-sm" style={{ background: getAvatarGradient(user?.name) }}>{getInitials(user?.name)}</div>
            <div className="thought-meta">
              <span className="thought-author">{user?.name}</span>
              <span className="badge programme-badge">{user?.programme || 'Student'}</span>
            </div>
          </div>

          <form onSubmit={handleCreatePost} className="thought-form">
            <textarea
              className="thought-textarea"
              rows={3}
              placeholder="Share a research idea, project update, or technical discussion..."
              value={newContent}
              onChange={(e) => setNewContent(e.target.value)}
            />
            <div className="thought-toolbar">
              <button
                type="submit"
                className="btn btn-primary"
                disabled={posting || !newContent.trim()}
              >
                {posting ? 'Publishing...' : 'Share with Campus'}
              </button>
            </div>
          </form>
        </section>

        {/* Error Notification */}
        {error && <div className="alert alert-error">{error}</div>}

        {/* Posts Stream */}
        {loading ? (
          <div className="loading-card card">
            <div className="spinner"></div>
            <p>Gathering posts across your network...</p>
          </div>
        ) : posts.length === 0 ? (
          <div className="empty-state card">
            <div className="empty-icon-wrap">
              <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <circle cx="12" cy="12" r="10"></circle>
                <line x1="12" y1="8" x2="12" y2="12"></line>
                <line x1="12" y1="16" x2="12.01" y2="16"></line>
              </svg>
            </div>
            <h3>No discussions yet</h3>
            <p>Be the first to publish a technical update or connect with classmates below!</p>
            <Link to="/explore" className="btn btn-primary" style={{ marginTop: '1rem' }}>
              Explore Student Directory
            </Link>
          </div>
        ) : (
          <div className="posts-stream">
            {posts.map((post) => (
              <PostCard key={post.id} post={post} onPostUpdated={loadData} />
            ))}
          </div>
        )}
      </main>

      {/* Right Sidebar */}
      <aside className="stream-aside">
        {/* People You May Know */}
        {suggestions.length > 0 && (
          <div className="aside-card suggestions-card">
            <div className="aside-card-header">
              <h4>People You May Know</h4>
              <Link to="/explore" className="aside-link">All</Link>
            </div>
            <p className="aside-subtitle">People with similar interests</p>

            <div className="aside-suggestions-list">
              {suggestions.slice(0, 4).map((sugg) => (
                <div key={sugg.user.username} className="aside-sugg-row">
                  <Link to={`/profile/${sugg.user.username}`} className="aside-sugg-user">
                    <div className="avatar avatar-sm" style={{ background: getAvatarGradient(sugg.user.name) }}>{getInitials(sugg.user.name)}</div>
                    <div className="aside-sugg-info">
                      <span className="aside-sugg-name">{sugg.user.name}</span>
                      <span className="aside-sugg-meta">
                        {sugg.user.programme || 'Student'} • {sugg.mutual_count} mutual
                      </span>
                    </div>
                  </Link>
                  <button
                    className="btn btn-outline-primary btn-xs"
                    onClick={() => handleConnect(sugg.user.username)}
                    disabled={sendingReq[sugg.user.username]}
                  >
                    + Connect
                  </button>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Campus Quick Links Card */}
        <div className="aside-card campus-badge-card">
          <div className="campus-badge-header">
            <div className="campus-icon-wrap">
              <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <path d="M3 21h18M3 10h18M5 10v11M19 10v11M9 10v11M15 10v11M12 2L2 7h20L12 2z"></path>
              </svg>
            </div>
            <div>
              <strong>Chanakya University</strong>
              <small>All-Campus Student Network</small>
            </div>
          </div>
          <p className="campus-motto">
            Connecting students across Engineering, Sciences, Arts, Biotech & Management.
          </p>
        </div>
      </aside>
    </div>
  );
}

export default FeedPage;
