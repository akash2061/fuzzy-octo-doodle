import { useState } from 'react'
import { useAuth } from '../context/AuthContext'
import { authApi } from '../services/api'

export default function ProfilePage() {
  const { user, setUser } = useAuth()
  const [username, setUsername] = useState(user?.username || '')
  const [bio, setBio] = useState(user?.bio || '')
  const [country, setCountry] = useState(user?.country || '')
  const [avatarUrl, setAvatarUrl] = useState(user?.avatar_url || '')
  const [profileSuccessMessage, setProfileSuccessMessage] = useState('')
  const [profileErrorMessage, setProfileErrorMessage] = useState('')

  const [currentPassword, setCurrentPassword] = useState('')
  const [newPassword, setNewPassword] = useState('')
  const [passwordSuccessMessage, setPasswordSuccessMessage] = useState('')
  const [passwordErrorMessage, setPasswordErrorMessage] = useState('')

  const handleProfileSave = async (event) => {
    event.preventDefault()
    setProfileSuccessMessage('')
    setProfileErrorMessage('')
    try {
      const updatedUser = await authApi.updateProfile({
        username,
        bio,
        country,
        avatar_url: avatarUrl,
      })
      setUser(updatedUser)
      setProfileSuccessMessage('Profile updated.')
    } catch (error) {
      setProfileErrorMessage(error.message)
    }
  }

  const handlePasswordSave = async (event) => {
    event.preventDefault()
    setPasswordSuccessMessage('')
    setPasswordErrorMessage('')
    try {
      await authApi.changePassword({
        current_password: currentPassword,
        new_password: newPassword,
      })
      setCurrentPassword('')
      setNewPassword('')
      setPasswordSuccessMessage('Password updated successfully.')
    } catch (error) {
      setPasswordErrorMessage(error.message)
    }
  }

  return (
    <div className="grid">
      <div className="card">
        <h2 style={{ marginTop: 0 }}>Player Profile</h2>
        <p className="muted">
          Email: {user?.email} · Rating: <strong>{user?.rating}</strong> Elo
        </p>
        {profileErrorMessage && <div className="alert-error">{profileErrorMessage}</div>}
        {profileSuccessMessage && <div className="alert-success">{profileSuccessMessage}</div>}

        <form onSubmit={handleProfileSave}>
          <div className="form-group">
            <label htmlFor="profile-username">Username</label>
            <input
              id="profile-username"
              value={username}
              onChange={(event) => setUsername(event.target.value)}
              required
              minLength={3}
            />
          </div>
          <div className="form-group">
            <label htmlFor="profile-country">Country</label>
            <input
              id="profile-country"
              value={country}
              onChange={(event) => setCountry(event.target.value)}
              placeholder="e.g. India, US"
            />
          </div>
          <div className="form-group">
            <label htmlFor="profile-avatar">Avatar URL</label>
            <input
              id="profile-avatar"
              type="url"
              value={avatarUrl}
              onChange={(event) => setAvatarUrl(event.target.value)}
              placeholder="https://..."
            />
          </div>
          <div className="form-group">
            <label htmlFor="profile-bio">Bio</label>
            <textarea
              id="profile-bio"
              rows={3}
              value={bio}
              onChange={(event) => setBio(event.target.value)}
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
        {passwordErrorMessage && <div className="alert-error">{passwordErrorMessage}</div>}
        {passwordSuccessMessage && <div className="alert-success">{passwordSuccessMessage}</div>}

        <form onSubmit={handlePasswordSave}>
          <div className="form-group">
            <label htmlFor="current-password">Current Password</label>
            <input
              id="current-password"
              type="password"
              required
              value={currentPassword}
              onChange={(event) => setCurrentPassword(event.target.value)}
            />
          </div>
          <div className="form-group">
            <label htmlFor="new-password">New Password</label>
            <input
              id="new-password"
              type="password"
              required
              minLength={8}
              value={newPassword}
              onChange={(event) => setNewPassword(event.target.value)}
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
