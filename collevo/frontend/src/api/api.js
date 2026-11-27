const BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

/**
 * Helper: get the stored JWT token from localStorage.
 */
function getToken() {
  return localStorage.getItem('collevo_token');
}

/**
 * Helper: build headers with auth token.
 */
function authHeaders() {
  const token = getToken();
  return {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
  };
}

/**
 * Helper: handle the response — parse JSON and handle 401s.
 */
async function handleResponse(res) {
  if (res.status === 401) {
    // Token expired or invalid — clear auth and redirect
    localStorage.removeItem('collevo_token');
    localStorage.removeItem('collevo_user');
    window.location.href = '/login';
    throw new Error('Unauthorized');
  }

  const data = await res.json();

  if (!res.ok) {
    throw new Error(data.detail || `Request failed with status ${res.status}`);
  }

  return data;
}

// ============================================================
// AUTH API
// ============================================================

/** POST /api/auth/login — Authenticate user */
export async function loginUser(username, password) {
  const res = await fetch(`${BASE_URL}/api/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, password }),
  });
  return handleResponse(res);
}

/** POST /api/auth/signup — Register new user */
export async function signupUser(userData) {
  const res = await fetch(`${BASE_URL}/api/auth/signup`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(userData),
  });
  return handleResponse(res);
}

/** GET /api/auth/me — Get current user profile */
export async function getCurrentUser() {
  const res = await fetch(`${BASE_URL}/api/auth/me`, {
    headers: authHeaders(),
  });
  return handleResponse(res);
}

// ============================================================
// CONNECTIONS API
// ============================================================

/** POST /api/connections/request/:toUser — Send a connection request */
export async function sendConnectionRequest(toUser) {
  const res = await fetch(`${BASE_URL}/api/connections/request/${toUser}`, {
    method: 'POST',
    headers: authHeaders(),
  });
  return handleResponse(res);
}

/** POST /api/connections/accept/:fromUser — Accept a connection request */
export async function acceptConnectionRequest(fromUser) {
  const res = await fetch(`${BASE_URL}/api/connections/accept/${fromUser}`, {
    method: 'POST',
    headers: authHeaders(),
  });
  return handleResponse(res);
}

/** POST /api/connections/reject/:fromUser — Reject a connection request */
export async function rejectConnectionRequest(fromUser) {
  const res = await fetch(`${BASE_URL}/api/connections/reject/${fromUser}`, {
    method: 'POST',
    headers: authHeaders(),
  });
  return handleResponse(res);
}

/** POST /api/connections/cancel/:toUser — Cancel a sent request */
export async function cancelConnectionRequest(toUser) {
  const res = await fetch(`${BASE_URL}/api/connections/cancel/${toUser}`, {
    method: 'POST',
    headers: authHeaders(),
  });
  return handleResponse(res);
}

/** DELETE /api/connections/:username — Remove a connection */
export async function removeConnection(username) {
  const res = await fetch(`${BASE_URL}/api/connections/${username}`, {
    method: 'DELETE',
    headers: authHeaders(),
  });
  return handleResponse(res);
}

/** GET /api/connections — Get my connections */
export async function getMyConnections() {
  const res = await fetch(`${BASE_URL}/api/connections`, {
    headers: authHeaders(),
  });
  return handleResponse(res);
}

/** GET /api/connections/pending — Get incoming connection requests */
export async function getPendingRequests() {
  const res = await fetch(`${BASE_URL}/api/connections/pending`, {
    headers: authHeaders(),
  });
  return handleResponse(res);
}

/** GET /api/connections/sent — Get sent connection requests */
export async function getSentRequests() {
  const res = await fetch(`${BASE_URL}/api/connections/sent`, {
    headers: authHeaders(),
  });
  return handleResponse(res);
}

/** GET /api/connections/mutual/:username — Get mutual connections with a user */
export async function getMutualConnections(username) {
  const res = await fetch(`${BASE_URL}/api/connections/mutual/${username}`, {
    headers: authHeaders(),
  });
  return handleResponse(res);
}

/** GET /api/connections/degree/:username — Get degree of connection + path */
export async function getConnectionDegree(username) {
  const res = await fetch(`${BASE_URL}/api/connections/degree/${username}`, {
    headers: authHeaders(),
  });
  return handleResponse(res);
}

/** GET /api/connections/suggestions — Get people-you-may-know suggestions */
export async function getSuggestions() {
  const res = await fetch(`${BASE_URL}/api/connections/suggestions`, {
    headers: authHeaders(),
  });
  return handleResponse(res);
}

// ============================================================
// POSTS API
// ============================================================

/** POST /api/posts — Create a new post */
export async function createPost(content) {
  const res = await fetch(`${BASE_URL}/api/posts`, {
    method: 'POST',
    headers: authHeaders(),
    body: JSON.stringify({ content }),
  });
  return handleResponse(res);
}

/** DELETE /api/posts/:postId — Delete a post */
export async function deletePost(postId) {
  const res = await fetch(`${BASE_URL}/api/posts/${postId}`, {
    method: 'DELETE',
    headers: authHeaders(),
  });
  return handleResponse(res);
}

/** GET /api/posts/user/:username — Get a user's posts */
export async function getUserPosts(username) {
  const res = await fetch(`${BASE_URL}/api/posts/user/${username}`, {
    headers: authHeaders(),
  });
  return handleResponse(res);
}

/** GET /api/posts/feed — Get the home feed */
export async function getFeed() {
  const res = await fetch(`${BASE_URL}/api/posts/feed`, {
    headers: authHeaders(),
  });
  return handleResponse(res);
}

/** POST /api/posts/:postId/like — Like a post */
export async function likePost(postId) {
  const res = await fetch(`${BASE_URL}/api/posts/${postId}/like`, {
    method: 'POST',
    headers: authHeaders(),
  });
  return handleResponse(res);
}

/** DELETE /api/posts/:postId/like — Unlike a post */
export async function unlikePost(postId) {
  const res = await fetch(`${BASE_URL}/api/posts/${postId}/like`, {
    method: 'DELETE',
    headers: authHeaders(),
  });
  return handleResponse(res);
}

/** POST /api/posts/:postId/comments — Add a comment */
export async function addComment(postId, content, parentId = null) {
  const body = { content };
  if (parentId) body.parent_id = parentId;

  const res = await fetch(`${BASE_URL}/api/posts/${postId}/comments`, {
    method: 'POST',
    headers: authHeaders(),
    body: JSON.stringify(body),
  });
  return handleResponse(res);
}

/** GET /api/posts/:postId/comments — Get comments for a post */
export async function getComments(postId) {
  const res = await fetch(`${BASE_URL}/api/posts/${postId}/comments`, {
    headers: authHeaders(),
  });
  return handleResponse(res);
}

// ============================================================
// SEARCH API
// ============================================================

/** GET /api/search?q=prefix — Search users by prefix */
export async function searchUsers(query) {
  const res = await fetch(`${BASE_URL}/api/search?q=${encodeURIComponent(query)}`, {
    headers: authHeaders(),
  });
  return handleResponse(res);
}
