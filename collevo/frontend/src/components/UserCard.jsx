import React from 'react';
import { Link } from 'react-router-dom';
import { getInitials, getAvatarGradient } from '../utils';

/**
 * UserCard.jsx — Displays a student card with avatar, details, and connection action.
 */
function UserCard({
  user,
  actionType = 'connect', // 'connect', 'accept', 'cancel', 'remove', 'none'
  onAction,
  actionLoading = false,
  extraBadge = null
}) {
  if (!user) return null;

  return (
    <div className="user-card card">
      <div className="user-card-content">
        <Link to={`/profile/${user.username}`} className="user-card-link">
          <div className="avatar avatar-md" style={{ background: getAvatarGradient(user.name) }}>{getInitials(user.name)}</div>
          <div className="user-info">
            <h4 className="user-name">{user.name}</h4>
            <span className="user-username">@{user.username}</span>
            {(user.programme || user.year) && (
              <p className="user-meta">
                {user.programme} {user.year ? `• Year ${user.year}` : ''}
              </p>
            )}
            {user.bio && <p className="user-bio">{user.bio}</p>}
            {user.skills && (
              <div className="skills-tags">
                {user.skills.split(',').map((skill, idx) => (
                  <span key={idx} className="badge badge-light">
                    {skill.trim()}
                  </span>
                ))}
              </div>
            )}
          </div>
        </Link>
      </div>

      <div className="user-card-actions">
        {extraBadge}

        {actionType === 'connect' && (
          <button
            className="btn btn-primary btn-sm"
            onClick={() => onAction && onAction(user.username, 'connect')}
            disabled={actionLoading}
          >
            Connect
          </button>
        )}

        {actionType === 'pending_outgoing' && (
          <button
            className="btn btn-secondary btn-sm"
            onClick={() => onAction && onAction(user.username, 'cancel')}
            disabled={actionLoading}
          >
            Cancel Request
          </button>
        )}

        {actionType === 'pending_incoming' && (
          <div className="btn-group">
            <button
              className="btn btn-success btn-sm"
              onClick={() => onAction && onAction(user.username, 'accept')}
              disabled={actionLoading}
            >
              Accept
            </button>
            <button
              className="btn btn-outline-danger btn-sm"
              onClick={() => onAction && onAction(user.username, 'reject')}
              disabled={actionLoading}
            >
              Reject
            </button>
          </div>
        )}

        {actionType === 'connected' && (
          <div className="btn-group">
            <span className="badge badge-success">Connected</span>
            <button
              className="btn btn-outline-danger btn-sm"
              onClick={() => onAction && onAction(user.username, 'remove')}
              disabled={actionLoading}
            >
              Remove
            </button>
          </div>
        )}
      </div>
    </div>
  );
}

export default UserCard;
