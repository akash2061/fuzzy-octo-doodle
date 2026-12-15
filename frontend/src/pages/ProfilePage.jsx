import { useState } from 'react'
import { useAuth } from '../context/AuthContext'
import { authApi } from '../services/api'

export default function ProfilePage() {
  const { user, setUser } = useAuth()
  const [username, setUsername] = useState(user?.username || '')
  const [bio, setBio] = useState(user?.bio || '')
  const [country, setCountry] = useState(user?.country || '')
  const [avatarUrl, setAvatarUrl] = useState(user?.avatar_url || '')
  const [profileMsg, setProfileMsg] = useState('')
  const [profileErr, setProfileErr] = useState('')

  const [currentPassword, setCurrentPassword] = useState('')
  const [newPassword, setNewPassword] = useState('')
  const [pwMsg, setPwMsg] = useState('')
  const [pwErr, setPwErr] = useState('')

  const handleProfileSave = async (e) => {
    e.preventDefault()
    setProfileMsg('')
    setProfileErr('')
    try {
      const updated = await authApi.updateProfile({
        username,
        bio,
        country,
        avatar_url: avatarUrl,
      })
      setUser(updated)
      setProfileMsg('Profile updated.')
    } catch (err) {
      setProfileErr(err.message)
    }
  }

  const handlePasswordSave = async (e) => {
    e.preventDefault()
    setPwMsg('')
    setPwErr('')
    try {
      await authApi.changePassword({
        current_password: currentPassword,
        new_password: newPassword,
      })
      setCurrentPassword('')
      setNewPassword('')
      setPwMsg('Password updated successfully.')
    } catch (err) {
      setPwErr(err.message)
    }
  }

  return (
    <div className="grid">
      <div className="card">
        <h2 style={{ marginTop: 0 }}>Player Profile</h2>
        <p className="muted">
          Email: {user?.email} · Rating: <strong>{user?.rating}</strong> Elo
        </p>
        {profileErr && <div className="alert-error">{profileErr}</div>}
        {profileMsg && <div className="alert-success">{profileMsg}</div>}

        <form onSubmit={handleProfileSave}>
          <div className="form-group">
            <label htmlFor="prof-username">Username</label>
            <input
              id="prof-username"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              required
              minLength={3}
            />
          </div>
          <div className="form-group">
            <label htmlFor="prof-country">Country</label>
            <input
              id="prof-country"
              value={country}
              onChange={(e) => setCountry(e.target.value)}
              placeholder="e.g. India, US"
            />
          </div>
          <div className="form-group">
            <label htmlFor="prof-avatar">Avatar URL</label>
            <input
              id="prof-avatar"
              type="url"
              value={avatarUrl}
              onChange={(e) => setAvatarUrl(e.target.value)}
              placeholder="https://..."
            />
          </div>
          <div className="form-group">
            <label htmlFor="prof-bio">Bio</label>
            <textarea
              id="prof-bio"
              rows={3}
              value={bio}
              onChange={(e) => setBio(e.target.value)}
              placeholder="Favorite openings, chess goals..."
            />
          </div>
          <button type="submit" className="btn">
            Save Profile
          </button>
        </form>
      </div>

      <div className="card">
        <h2 style={{ marginTop: 0 }}>Change Password</h2>
        {pwErr && <div className="alert-error">{pwErr}</div>}
        {pwMsg && <div className="alert-success">{pwMsg}</div>}

        <form onSubmit={handlePasswordSave}>
          <div className="form-group">
            <label htmlFor="curr-pw">Current Password</label>
            <input
              id="curr-pw"
              type="password"
              required
              value={currentPassword}
              onChange={(e) => setCurrentPassword(e.target.value)}
            />
          </div>
          <div className="form-group">
            <label htmlFor="new-pw">New Password</label>
            <input
              id="new-pw"
              type="password"
              required
              minLength={8}
              value={newPassword}
              onChange={(e) => setNewPassword(e.target.value)}
            />
          </div>
          <button type="submit" className="btn">
            Update Password
          </button>
        </form>
      </div>
    </div>
  )
}
