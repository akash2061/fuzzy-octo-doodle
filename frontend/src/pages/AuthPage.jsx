import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

export default function AuthPage() {
  const [mode, setMode] = useState('login')
  const [username, setUsername] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [submitting, setSubmitting] = useState(false)

  const { login, register, continueAsGuest } = useAuth()
  const navigate = useNavigate()

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setSuccess('')
    setSubmitting(true)
    try {
      if (mode === 'login') {
        await login(email, password)
        navigate('/')
      } else {
        await register(username, email, password)
        setSuccess('Account created with a provisional 1200 Elo rating. You can now log in.')
        setMode('login')
        setPassword('')
      }
    } catch (err) {
      setError(err.message)
    } finally {
      setSubmitting(false)
    }
  }

  const handleGuest = () => {
    continueAsGuest()
    navigate('/')
  }

  return (
    <div style={{ maxWidth: 440, margin: '2rem auto' }}>
      <div className="card">
        <div className="row-actions" style={{ marginBottom: '1rem' }}>
          <button
            type="button"
            className={`btn ${mode === 'login' ? '' : 'btn-secondary'}`}
            onClick={() => {
              setMode('login')
              setError('')
            }}
          >
            Log In
          </button>
          <button
            type="button"
            className={`btn ${mode === 'register' ? '' : 'btn-secondary'}`}
            onClick={() => {
              setMode('register')
              setError('')
            }}
          >
            Sign Up
          </button>
        </div>

        <h2>{mode === 'login' ? 'Welcome back' : 'Create your chess account'}</h2>
        <p className="muted" style={{ marginTop: 0 }}>
          {mode === 'login'
            ? 'Sign in to play rated games, join tournaments, and track your Elo.'
            : 'New accounts start at 1200 provisional Elo.'}
        </p>

        {error && <div className="alert-error">{error}</div>}
        {success && <div className="alert-success">{success}</div>}

        <form onSubmit={handleSubmit}>
          {mode === 'register' && (
            <div className="form-group">
              <label htmlFor="username">Username</label>
              <input
                id="username"
                type="text"
                required
                minLength={3}
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                placeholder="chess_player"
              />
            </div>
          )}

          <div className="form-group">
            <label htmlFor="email">Email</label>
            <input
              id="email"
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="player@example.com"
            />
          </div>

          <div className="form-group">
            <label htmlFor="password">Password</label>
            <input
              id="password"
              type="password"
              required
              minLength={8}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="At least 8 characters"
            />
          </div>

          <button type="submit" className="btn" style={{ width: '100%' }} disabled={submitting}>
            {submitting ? 'Please wait...' : mode === 'login' ? 'Log In' : 'Create Account'}
          </button>
        </form>

        <hr style={{ borderColor: 'var(--border)', margin: '1.25rem 0' }} />

        <button
          type="button"
          className="btn btn-secondary"
          style={{ width: '100%' }}
          onClick={handleGuest}
        >
          Continue as Guest
        </button>
        <p className="muted" style={{ fontSize: '0.82rem', marginBottom: 0 }}>
          Guests can play local two-player games, Beginner/Intermediate AI, and view public learning content (no rating or saved history).
        </p>
      </div>
    </div>
  )
}
