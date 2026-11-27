/**
 * formatTimeAgo — Converts an ISO timestamp to a human-readable relative time.
 * Example: "2 hours ago", "just now", "3 days ago"
 */
export function formatTimeAgo(timestamp) {
  if (!timestamp) return '';

  const now = new Date();
  const date = new Date(timestamp);
  const seconds = Math.floor((now - date) / 1000);

  if (seconds < 0) return 'just now';

  const intervals = [
    { label: 'year', seconds: 31536000 },
    { label: 'month', seconds: 2592000 },
    { label: 'week', seconds: 604800 },
    { label: 'day', seconds: 86400 },
    { label: 'hour', seconds: 3600 },
    { label: 'minute', seconds: 60 },
  ];

  for (const interval of intervals) {
    const count = Math.floor(seconds / interval.seconds);
    if (count >= 1) {
      return `${count} ${interval.label}${count > 1 ? 's' : ''} ago`;
    }
  }

  return 'just now';
}

/**
 * getInitials — Generate avatar initials from a name.
 * "John Doe" -> "JD", "alice" -> "A"
 */
export function getInitials(name) {
  if (!name) return '?';
  const parts = name.trim().split(' ');
  if (parts.length >= 2) {
    return (parts[0][0] + parts[parts.length - 1][0]).toUpperCase();
  }
  return parts[0][0].toUpperCase();
}

/**
 * getAvatarColor — Generate a consistent color from a string (username/name).
 * Uses a simple hash to pick from a palette of pleasant colors.
 */
export function getAvatarColor(str) {
  const colors = [
    '#6366f1', '#8b5cf6', '#a855f7', '#d946ef',
    '#ec4899', '#f43f5e', '#ef4444', '#f97316',
    '#eab308', '#22c55e', '#14b8a6', '#06b6d4',
    '#3b82f6', '#6366f1',
  ];

  if (!str) return colors[0];

  let hash = 0;
  for (let i = 0; i < str.length; i++) {
    hash = str.charCodeAt(i) + ((hash << 5) - hash);
  }

  return colors[Math.abs(hash) % colors.length];
}

/**
 * getAvatarGradient — Returns a clean, modern tech gradient for avatars.
 */
export function getAvatarGradient(str) {
  const techGradients = [
    'linear-gradient(135deg, #1d4ed8, #2563eb)', // Royal Blue
    'linear-gradient(135deg, #0f766e, #0d9488)', // Deep Teal
    'linear-gradient(135deg, #312e81, #4338ca)', // Modern Indigo
    'linear-gradient(135deg, #0369a1, #0284c7)', // Ocean Blue
    'linear-gradient(135deg, #1e293b, #334155)', // Crisp Slate
    'linear-gradient(135deg, #047857, #059669)', // Deep Emerald
    'linear-gradient(135deg, #475569, #64748b)', // Tech Charcoal
    'linear-gradient(135deg, #1e40af, #3b82f6)', // Electric Navy
  ];

  if (!str) return techGradients[0];

  let hash = 0;
  for (let i = 0; i < str.length; i++) {
    hash = str.charCodeAt(i) + ((hash << 5) - hash);
  }

  return techGradients[Math.abs(hash) % techGradients.length];
}
