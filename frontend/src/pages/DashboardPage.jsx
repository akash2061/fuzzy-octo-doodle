import { Link } from 'react-router-dom'
import { ROUTES } from '../app/routes'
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
            <Link to={ROUTES.AUTH}>Register or log in</Link> to unlock rated matchmaking, private rooms, chat, friends, history, and tournaments.
          </p>
        )}
      </div>

      <div className="grid">
        <div className="card">
          <h3>Private Rooms & Live Play</h3>
          <p className="muted">
            {isGuest
              ? 'Registered players only. Sign up to create or join real-time private rooms with clocks and reconnect protection.'
              : 'Create or join a real-time private room with Bullet, Blitz, Rapid, or Classical time controls.'}
          </p>
          {user && (
            <Link to={ROUTES.PLAY} className="btn">
              Play Now
            </Link>
          )}
        </div>

        <div className="card">
          <h3>Local Two-Player</h3>
          <p className="muted">
            Play pass-and-play chess on one device with legal move validation and optional clocks (unrated, not saved).
          </p>
          <Link to={ROUTES.LOCAL} className="btn btn-secondary">
            Open Local Board
          </Link>
        </div>

        <div className="card">
          <h3>Profile & Account</h3>
          <p className="muted">
            {user
              ? 'Manage your public bio, country, avatar, and password.'
              : 'Create an account to get a 1200 provisional Elo profile.'}
          </p>
          {user && (
            <Link to={ROUTES.PROFILE} className="btn btn-secondary">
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
            <Link to={ROUTES.MODERATION} className="btn btn-secondary">
              {user.role === 'ADMIN' ? 'Admin Moderation' : 'Reports'}
            </Link>
          )}
        </div>
      </div>
    </div>
  )
}
