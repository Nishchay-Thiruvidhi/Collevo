import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { likePost, unlikePost, deletePost } from '../api/api';
import CommentSection from './CommentSection';
import { formatTimeAgo, getInitials, getAvatarGradient } from '../utils';

/**
 * PostCard — Displays a single post with author info, content, likes, and comments.
 */
function PostCard({ post, onPostUpdated }) {
  const { user } = useAuth();
  const [showComments, setShowComments] = useState(false);
  const [liked, setLiked] = useState(post.is_liked ?? post.liked_by_me ?? false);
  const [likeCount, setLikeCount] = useState(post.likes_count ?? post.likes ?? 0);
  const [isDeleting, setIsDeleting] = useState(false);

  const authorName = post.author?.name || post.author_name || post.username;
  const commentsCount = post.comments_count ?? post.comment_count ?? (post.comments ? post.comments.length : 0);

  // Handle like/unlike toggle
  const handleLikeToggle = async () => {
    try {
      if (liked) {
        await unlikePost(post.id);
        setLiked(false);
        setLikeCount((prev) => Math.max(0, prev - 1));
      } else {
        await likePost(post.id);
        setLiked(true);
        setLikeCount((prev) => prev + 1);
      }
      if (onPostUpdated) onPostUpdated();
    } catch (err) {
      console.error('Like toggle failed:', err);
    }
  };

  // Handle post deletion (only by the author)
  const handleDelete = async () => {
    if (!window.confirm('Delete this post?')) return;
    setIsDeleting(true);
    try {
      await deletePost(post.id);
      if (onPostUpdated) onPostUpdated();
    } catch (err) {
      console.error('Delete failed:', err);
      setIsDeleting(false);
    }
  };

  const isOwnPost = user?.username === post.username;

  return (
    <div className="post-card card">
      {/* Post header: author info + timestamp */}
      <div className="post-header">
        <Link to={`/profile/${post.username}`} className="post-author-link">
          <div className="avatar avatar-md" style={{ background: getAvatarGradient(authorName) }}>
            {getInitials(authorName)}
          </div>
          <div className="post-author-info">
            <span className="post-author-name">{authorName}</span>
            <span className="post-timestamp">{formatTimeAgo(post.created_at)}</span>
          </div>
        </Link>

        {/* Delete button (only for own posts) */}
        {isOwnPost && (
          <button
            className="btn-icon btn-delete"
            onClick={handleDelete}
            disabled={isDeleting}
            title="Delete post"
          >
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <path d="M3 6h18m-2 0v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6m3 0V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2"></path>
            </svg>
          </button>
        )}
      </div>

      {/* Post content */}
      <div className="post-content">
        <p>{post.content}</p>
      </div>

      {/* Post stats bar */}
      {(likeCount > 0 || commentsCount > 0) && (
        <div className="post-stats">
          {likeCount > 0 && (
            <span className="stats-likes">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor" className="stat-heart-icon">
                <path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z"/>
              </svg>
              {likeCount} {likeCount === 1 ? 'like' : 'likes'}
            </span>
          )}
          {commentsCount > 0 && (
            <span
              className="comment-count-link"
              onClick={() => setShowComments(!showComments)}
            >
              {commentsCount} {commentsCount === 1 ? 'comment' : 'comments'}
            </span>
          )}
        </div>
      )}

      {/* Action buttons: like + comment */}
      <div className="post-actions">
        <button
          className={`post-action-btn ${liked ? 'liked' : ''}`}
          onClick={handleLikeToggle}
        >
          {liked ? (
            <>
              <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
                <path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z"/>
              </svg>
              <span>Liked</span>
            </>
          ) : (
            <>
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"></path>
              </svg>
              <span>Like</span>
            </>
          )}
        </button>
        <button
          className={`post-action-btn ${showComments ? 'active-comments' : ''}`}
          onClick={() => setShowComments(!showComments)}
        >
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"></path>
          </svg>
          <span>Comment</span>
        </button>
      </div>

      {/* Comments section (toggled) */}
      {showComments && (
        <CommentSection postId={post.id} onCommentAdded={onPostUpdated} />
      )}
    </div>
  );
}

export default PostCard;
