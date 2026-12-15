import { Link } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

export default function DashboardPage() {
  const { user, isGuest } = useAuth()

  return (
    <div>
      <div className="card">
        <h1 style={{ marginTop: 0 }}>
          {user ? `Welcome, ${user.username}` : 'Guest Mode'}
        </h1>
        {user ? (
          <div className="row-actions" style={{ alignItems: 'center' }}>
            <span className="badge badge-active">Rating: {user.rating} Elo</span>
            <span className="badge">Role: {user.role}</span>
            <span className="badge">Status: {user.status}</span>
          </div>
        ) : (
          <p className="muted" style={{ marginBottom: 0 }}>
            You are browsing as a Guest.{' '}
            <Link to="/auth">Register or log in</Link> to unlock rated matchmaking, private rooms, chat, friends, history, and tournaments.
          </p>
        )}
      </div>

      <div className="grid">
        <div className="card">
          <h3>Online Matchmaking</h3>
          <p className="muted">
            {isGuest
              ? 'Registered players only. Sign up to play rated Bullet, Blitz, Rapid, and Classical games.'
              : 'Coming in Phase 2–3: real-time rated matchmaking (±200 to ±400 Elo) and private rooms.'}
          </p>
        </div>

        <div className="card">
          <h3>Play vs Computer</h3>
          <p className="muted">
            Coming in Phase 4: Stockfish-powered AI opponent (Guests limited to Beginner & Intermediate).
          </p>
        </div>

        <div className="card">
          <h3>Profile & Account</h3>
          <p className="muted">
            {user
              ? 'Manage your public bio, country, avatar, and password.'
              : 'Create an account to get a 1200 provisional Elo profile.'}
          </p>
          {user && (
            <Link to="/profile" className="btn btn-secondary">
              Open Profile
            </Link>
          )}
        </div>

        <div className="card">
          <h3>Safety & Moderation</h3>
          <p className="muted">
            {user?.role === 'ADMIN'
              ? 'Review player reports and manage account suspensions.'
              : 'Report misconduct or view your submitted reports.'}
          </p>
          {user && (
            <Link to="/moderation" className="btn btn-secondary">
              {user.role === 'ADMIN' ? 'Admin Moderation' : 'Reports'}
            </Link>
          )}
        </div>
      </div>
    </div>
  )
}
