import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { getComments, addComment } from '../api/api';
import { formatTimeAgo, getInitials, getAvatarGradient } from '../utils';

/**
 * CommentSection — Displays threaded comments for a post.
 *
 * Features:
 * - Loads comments from the API
 * - Supports adding new top-level comments
 * - Supports replying to existing comments (threaded/nested)
 * - Shows author initials, name, timestamp, and content
 *
 * Props:
 * - postId: the post ID to load/add comments for
 * - onCommentAdded: callback when a new comment is added (to update counts)
 */
function CommentSection({ postId, onCommentAdded }) {
  const { user } = useAuth();
  const [comments, setComments] = useState([]);
  const [newComment, setNewComment] = useState('');
  const [replyTo, setReplyTo] = useState(null); // { id, username } of comment being replied to
  const [replyText, setReplyText] = useState('');
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);

  // Fetch comments when the component mounts
  useEffect(() => {
    loadComments();
  }, [postId]);

  const loadComments = async () => {
    try {
      const data = await getComments(postId);
      // The API may return a flat list or nested — we'll handle flat and build a tree
      setComments(Array.isArray(data) ? data : (data.comments || []));
    } catch (err) {
      console.error('Failed to load comments:', err);
    } finally {
      setLoading(false);
    }
  };

  // Submit a new top-level comment
  const handleSubmitComment = async (e) => {
    e.preventDefault();
    if (!newComment.trim() || submitting) return;

    setSubmitting(true);
    try {
      await addComment(postId, newComment.trim());
      setNewComment('');
      await loadComments();
      if (onCommentAdded) onCommentAdded();
    } catch (err) {
      console.error('Failed to add comment:', err);
    } finally {
      setSubmitting(false);
    }
  };

  // Submit a reply to an existing comment
  const handleSubmitReply = async (e) => {
    e.preventDefault();
    if (!replyText.trim() || submitting) return;

    setSubmitting(true);
    try {
      await addComment(postId, replyText.trim(), replyTo.id);
      setReplyText('');
      setReplyTo(null);
      await loadComments();
      if (onCommentAdded) onCommentAdded();
    } catch (err) {
      console.error('Failed to add reply:', err);
    } finally {
      setSubmitting(false);
    }
  };

  /**
   * Build a comment tree from a flat list.
   * Top-level comments have parent_id = null.
   * Replies have parent_id = some comment's id.
   */
  const buildCommentTree = (flatComments) => {
    const map = {};
    const roots = [];

    // First pass: index all comments by id
    flatComments.forEach((c) => {
      map[c.id] = { ...c, replies: [] };
    });

    // Second pass: attach replies to their parents
    flatComments.forEach((c) => {
      if (c.parent_id && map[c.parent_id]) {
        map[c.parent_id].replies.push(map[c.id]);
      } else {
        roots.push(map[c.id]);
      }
    });

    return roots;
  };

  // Recursive component to render a comment and its replies
  const renderComment = (comment, depth = 0) => (
    <div key={comment.id} className="comment" style={{ marginLeft: depth * 24 }}>
      <div className="comment-header">
        <Link to={`/profile/${comment.username}`} className="comment-author">
          <div className="avatar avatar-xs" style={{ background: getAvatarGradient(comment.author_name || comment.username) }}>
            {getInitials(comment.author_name || comment.username)}
          </div>
          <span className="comment-author-name">{comment.author_name || comment.username}</span>
        </Link>
        <span className="comment-time">{formatTimeAgo(comment.created_at)}</span>
      </div>
      <p className="comment-text">{comment.content}</p>
      <button
        className="btn-reply"
        onClick={() => setReplyTo({ id: comment.id, username: comment.username })}
      >
        Reply
      </button>

      {/* Reply input (if replying to this specific comment) */}
      {replyTo && replyTo.id === comment.id && (
        <form className="reply-form" onSubmit={handleSubmitReply}>
          <input
            type="text"
            value={replyText}
            onChange={(e) => setReplyText(e.target.value)}
            placeholder={`Reply to ${comment.author_name || comment.username}...`}
            autoFocus
            className="reply-input"
          />
          <div className="reply-actions">
            <button type="submit" className="btn btn-sm btn-primary" disabled={submitting}>
              Reply
            </button>
            <button
              type="button"
              className="btn btn-sm btn-secondary"
              onClick={() => { setReplyTo(null); setReplyText(''); }}
            >
              Cancel
            </button>
          </div>
        </form>
      )}

      {/* Render nested replies recursively */}
      {comment.replies && comment.replies.map((reply) => renderComment(reply, depth + 1))}
    </div>
  );

  const commentTree = buildCommentTree(comments);

  return (
    <div className="comment-section">
      {/* New comment input */}
      <form className="comment-form" onSubmit={handleSubmitComment}>
        <div className="avatar avatar-xs">
          {getInitials(user?.name)}
        </div>
        <input
          type="text"
          value={newComment}
          onChange={(e) => setNewComment(e.target.value)}
          placeholder="Write a comment..."
          className="comment-input"
        />
        <button type="submit" className="btn btn-sm btn-primary" disabled={submitting || !newComment.trim()}>
          Post
        </button>
      </form>

      {/* Comments list */}
      {loading ? (
        <div className="loading-text">Loading comments...</div>
      ) : commentTree.length === 0 ? (
        <p className="no-comments">No comments yet. Be the first!</p>
      ) : (
        <div className="comments-list">
          {commentTree.map((comment) => renderComment(comment))}
        </div>
      )}
    </div>
  );
}

export default CommentSection;
