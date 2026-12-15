import { useCallback, useEffect, useState } from 'react'
import { useAuth } from '../context/AuthContext'
import { moderationApi } from '../services/api'

export default function ModerationPage() {
  const { user } = useAuth()
  const isAdmin = user?.role === 'ADMIN'

  const [reportedUserId, setReportedUserId] = useState('')
  const [reason, setReason] = useState('')
  const [messageContent, setMessageContent] = useState('')
  const [myReports, setMyReports] = useState([])
  const [adminReports, setAdminReports] = useState([])
  const [adminUsers, setAdminUsers] = useState([])
  const [error, setError] = useState('')
  const [feedback, setFeedback] = useState('')

  const loadData = useCallback(async () => {
    try {
      const mine = await moderationApi.myReports()
      setMyReports(mine)
      if (isAdmin) {
        const [reports, users] = await Promise.all([
          moderationApi.adminReports(),
          moderationApi.adminUsers(),
        ])
        setAdminReports(reports)
        setAdminUsers(users)
      }
    } catch (err) {
      setError(err.message)
    }
  }, [isAdmin])

  useEffect(() => {
    loadData()
  }, [loadData])

  const handleSubmitReport = async (e) => {
    e.preventDefault()
    setError('')
    setFeedback('')
    try {
      await moderationApi.createReport({
        reported_user_id: Number(reportedUserId),
        reason,
        message_content: messageContent,
      })
      setReportedUserId('')
      setReason('')
      setMessageContent('')
      setFeedback('Report submitted to administrators.')
      await loadData()
    } catch (err) {
      setError(err.message)
    }
  }

  const handleReview = async (reportId, nextStatus) => {
    setError('')
    try {
      await moderationApi.reviewReport(reportId, { status: nextStatus })
      await loadData()
    } catch (err) {
      setError(err.message)
    }
  }

  const handleToggleSuspend = async (targetUser) => {
    setError('')
    try {
      if (targetUser.status === 'SUSPENDED') {
        await moderationApi.restoreUser(targetUser.id)
      } else {
        await moderationApi.suspendUser(targetUser.id)
      }
      await loadData()
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <div>
      {error && <div className="alert-error">{error}</div>}
      {feedback && <div className="alert-success">{feedback}</div>}

      <div className="card">
        <h2 style={{ marginTop: 0 }}>Report a Player</h2>
        <form onSubmit={handleSubmitReport}>
          <div className="form-group">
            <label htmlFor="rep-uid">Reported User ID</label>
            <input
              id="rep-uid"
              type="number"
              min="1"
              required
              value={reportedUserId}
              onChange={(e) => setReportedUserId(e.target.value)}
            />
          </div>
          <div className="form-group">
            <label htmlFor="rep-reason">Reason</label>
            <textarea
              id="rep-reason"
              rows={2}
              required
              minLength={3}
              value={reason}
              onChange={(e) => setReason(e.target.value)}
              placeholder="Describe the misconduct..."
            />
          </div>
          <div className="form-group">
            <label htmlFor="rep-msg">Message Snapshot (optional)</label>
            <input
              id="rep-msg"
              value={messageContent}
              onChange={(e) => setMessageContent(e.target.value)}
              placeholder="Quoted chat message"
            />
          </div>
          <button type="submit" className="btn">
            Submit Report
          </button>
        </form>
      </div>

      <div className="card">
        <h2 style={{ marginTop: 0 }}>My Submitted Reports</h2>
        {myReports.length === 0 ? (
          <p className="muted">No reports submitted yet.</p>
        ) : (
          <table className="table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Reported User</th>
                <th>Reason</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {myReports.map((r) => (
                <tr key={r.id}>
                  <td>#{r.id}</td>
                  <td>{r.reported_username}</td>
                  <td>{r.reason}</td>
                  <td><span className="badge">{r.status}</span></td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      {isAdmin && (
        <>
          <div className="card">
            <h2 style={{ marginTop: 0 }}>Admin: All Reports</h2>
            <table className="table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Reporter</th>
                  <th>Reported</th>
                  <th>Reason</th>
                  <th>Status</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {adminReports.map((r) => (
                  <tr key={r.id}>
                    <td>#{r.id}</td>
                    <td>{r.reporter_username}</td>
                    <td>{r.reported_username} ({r.reported_user_status})</td>
                    <td>{r.reason}</td>
                    <td><span className="badge">{r.status}</span></td>
                    <td className="row-actions">
                      <button
                        type="button"
                        className="btn btn-secondary"
                        onClick={() => handleReview(r.id, 'ACTION_TAKEN')}
                      >
                        Action Taken
                      </button>
                      <button
                        type="button"
                        className="btn btn-secondary"
                        onClick={() => handleReview(r.id, 'DISMISSED')}
                      >
                        Dismiss
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="card">
            <h2 style={{ marginTop: 0 }}>Admin: User Accounts</h2>
            <table className="table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Username</th>
                  <th>Role</th>
                  <th>Rating</th>
                  <th>Status</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {adminUsers.map((u) => (
                  <tr key={u.id}>
                    <td>{u.id}</td>
                    <td>{u.username}</td>
                    <td>{u.role}</td>
                    <td>{u.rating}</td>
                    <td>
                      <span className={`badge ${u.status === 'ACTIVE' ? 'badge-active' : 'badge-suspended'}`}>
                        {u.status}
                      </span>
                    </td>
                    <td>
                      {u.id !== user.id && (
                        <button
                          type="button"
                          className={`btn ${u.status === 'ACTIVE' ? 'btn-danger' : 'btn-secondary'}`}
                          onClick={() => handleToggleSuspend(u)}
                        >
                          {u.status === 'ACTIVE' ? 'Suspend' : 'Restore'}
                        </button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
    </div>
  )
}
