import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

function SignupPage() {
  const [formData, setFormData] = useState({
    username: '',
    password: '',
    name: '',
    programme: 'B.Tech CSAI',
    year: 1,
    bio: '',
    skills: ''
  });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const { signup, login } = useAuth();
  const navigate = useNavigate();

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: name === 'year' ? parseInt(value) || 1 : value
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      await signup(formData);
      // Automatically log in after registration
      await login(formData.username.trim(), formData.password);
      navigate('/');
    } catch (err) {
      setError(err.message || 'Registration failed. Username may already exist.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-container">
      <div className="auth-card card">
        <div className="auth-header">
          <h1 className="brand-title">🎓 Collevo</h1>
          <p className="brand-subtitle">Join the Chanakya University Community</p>
        </div>

        <form onSubmit={handleSubmit} className="auth-form">
          <h2 className="form-title">Create Account</h2>

          {error && <div className="alert alert-error">{error}</div>}

          <div className="form-row">
            <div className="form-group">
              <label htmlFor="name">Full Name *</label>
              <input
                id="name"
                name="name"
                type="text"
                className="input"
                placeholder="Enter your name"
                value={formData.name}
                onChange={handleChange}
                required
              />
            </div>
            <div className="form-group">
              <label htmlFor="username">Username *</label>
              <input
                id="username"
                name="username"
                type="text"
                className="input"
                placeholder="Enter username"
                value={formData.username}
                onChange={handleChange}
                required
              />
            </div>
          </div>

          <div className="form-group">
            <label htmlFor="password">Password *</label>
            <input
              id="password"
              name="password"
              type="password"
              className="input"
              placeholder="••••••••"
              value={formData.password}
              onChange={handleChange}
              required
            />
          </div>

          <div className="form-row">
            <div className="form-group">
              <label htmlFor="programme">School & Programme</label>
              <select
                id="programme"
                name="programme"
                className="input"
                value={formData.programme}
                onChange={handleChange}
              >
                <option value="B.Tech Computer Science & AI">B.Tech (Computer Science & AI)</option>
                <option value="B.Tech Electronics & Computing">B.Tech (Electronics & Computing)</option>
                <option value="B.Sc Biotechnology & Life Sciences">B.Sc (Biotechnology & Life Sciences)</option>
                <option value="B.A. Arts & Humanities">B.A. (Arts, Humanities & Social Sciences)</option>
                <option value="BBA Management & Commerce">BBA / Commerce & Management</option>
                <option value="B.Sc Natural & Applied Sciences">B.Sc (Natural & Applied Sciences)</option>
                <option value="School of Law & Public Policy">School of Law & Public Policy</option>
                <option value="Postgraduate / Research Scholar">Postgraduate / Research Scholar</option>
              </select>
            </div>
            <div className="form-group">
              <label htmlFor="year">Year of Study</label>
              <select
                id="year"
                name="year"
                className="input"
                value={formData.year}
                onChange={handleChange}
              >
                <option value={1}>1st Year</option>
                <option value={2}>2nd Year</option>
                <option value={3}>3rd Year</option>
                <option value={4}>4th Year</option>
              </select>
            </div>
          </div>

          <div className="form-group">
            <label htmlFor="skills">Skills & Interests (comma separated)</label>
            <input
              id="skills"
              name="skills"
              type="text"
              className="input"
              placeholder="e.g. Writing, Music, Coding, Design"
              value={formData.skills}
              onChange={handleChange}
            />
          </div>

          <div className="form-group">
            <label htmlFor="bio">Short Bio</label>
            <textarea
              id="bio"
              name="bio"
              className="input textarea"
              rows={2}
              placeholder="Tell others about yourself and your interests..."
              value={formData.bio}
              onChange={handleChange}
            />
          </div>

          <button type="submit" className="btn btn-primary btn-block" disabled={loading}>
            {loading ? 'Creating Account...' : 'Complete Sign Up'}
          </button>

          <p className="auth-switch">
            Already have an account? <Link to="/login">Sign in</Link>
          </p>
        </form>
      </div>
    </div>
  );
}

export default SignupPage;
