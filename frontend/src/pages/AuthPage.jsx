import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { ROUTES } from '../app/routes'
import { useAuth } from '../context/AuthContext'

const AUTH_MODE_LOGIN = 'login'
const AUTH_MODE_REGISTER = 'register'

export default function AuthPage() {
  const [authMode, setAuthMode] = useState(AUTH_MODE_LOGIN)
  const [username, setUsername] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [errorMessage, setErrorMessage] = useState('')
  const [successMessage, setSuccessMessage] = useState('')
  const [isSubmitting, setIsSubmitting] = useState(false)

  const { login, register, continueAsGuest } = useAuth()
  const navigate = useNavigate()

  const isLoginMode = authMode === AUTH_MODE_LOGIN

  const handleSubmit = async (event) => {
    event.preventDefault()
    setErrorMessage('')
    setSuccessMessage('')
    setIsSubmitting(true)
    try {
      if (isLoginMode) {
        await login(email, password)
        navigate(ROUTES.HOME)
      } else {
        await register(username, email, password)
        setSuccessMessage('Account created with a provisional 1200 Elo rating. You can now log in.')
        setAuthMode(AUTH_MODE_LOGIN)
        setPassword('')
      }
    } catch (error) {
      setErrorMessage(error.message)
    } finally {
      setIsSubmitting(false)
    }
  }

  const handleContinueAsGuest = () => {
    continueAsGuest()
    navigate(ROUTES.HOME)
  }

  return (
    <div style={{ maxWidth: 440, margin: '2rem auto' }}>
      <div className="card">
        <div className="row-actions" style={{ marginBottom: '1rem' }}>
          <button
            type="button"
            className={`btn ${isLoginMode ? '' : 'btn-secondary'}`}
            onClick={() => {
              setAuthMode(AUTH_MODE_LOGIN)
              setErrorMessage('')
            }}
          >
            Log In
          </button>
          <button
            type="button"
            className={`btn ${!isLoginMode ? '' : 'btn-secondary'}`}
            onClick={() => {
              setAuthMode(AUTH_MODE_REGISTER)
              setErrorMessage('')
            }}
          >
            Sign Up
          </button>
        </div>

        <h2>{isLoginMode ? 'Welcome back' : 'Create your chess account'}</h2>
        <p className="muted" style={{ marginTop: 0 }}>
          {isLoginMode
            ? 'Sign in to play rated games, join tournaments, and track your Elo.'
            : 'New accounts start at 1200 provisional Elo.'}
        </p>

        {errorMessage && <div className="alert-error">{errorMessage}</div>}
        {successMessage && <div className="alert-success">{successMessage}</div>}

        <form onSubmit={handleSubmit}>
          {!isLoginMode && (
            <div className="form-group">
              <label htmlFor="auth-username">Username</label>
              <input
                id="auth-username"
                type="text"
                required
                minLength={3}
                value={username}
                onChange={(event) => setUsername(event.target.value)}
                placeholder="chess_player"
              />
            </div>
          )}

          <div className="form-group">
            <label htmlFor="auth-email">Email</label>
            <input
              id="auth-email"
              type="email"
              required
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              placeholder="player@example.com"
            />
          </div>

          <div className="form-group">
            <label htmlFor="auth-password">Password</label>
            <input
              id="auth-password"
              type="password"
              required
              minLength={8}
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              placeholder="At least 8 characters"
            />
          </div>

          <button type="submit" className="btn" style={{ width: '100%' }} disabled={isSubmitting}>
            {isSubmitting ? 'Please wait...' : isLoginMode ? 'Log In' : 'Create Account'}
          </button>
        </form>

        <hr style={{ borderColor: 'var(--border)', margin: '1.25rem 0' }} />

        <button
          type="button"
          className="btn btn-secondary"
          style={{ width: '100%' }}
          onClick={handleContinueAsGuest}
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
