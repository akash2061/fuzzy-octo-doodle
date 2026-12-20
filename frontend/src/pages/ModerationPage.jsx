import { useCallback, useEffect, useState } from 'react'
import { useAuth } from '../context/AuthContext'
import { moderationApi } from '../services/api'

const ADMIN_ROLE = 'ADMIN'
const ACTIVE_STATUS = 'ACTIVE'
const SUSPENDED_STATUS = 'SUSPENDED'

export default function ModerationPage() {
  const { user } = useAuth()
  const isAdmin = user?.role === ADMIN_ROLE

  const [reportedUserId, setReportedUserId] = useState('')
  const [reason, setReason] = useState('')
  const [messageContent, setMessageContent] = useState('')
  const [myReports, setMyReports] = useState([])
  const [adminReports, setAdminReports] = useState([])
  const [adminUsers, setAdminUsers] = useState([])
  const [errorMessage, setErrorMessage] = useState('')
  const [feedbackMessage, setFeedbackMessage] = useState('')

  const loadModerationData = useCallback(async () => {
    try {
      const filedReports = await moderationApi.fetchMyReports()
      setMyReports(filedReports)
      if (isAdmin) {
        const [allReports, allUsers] = await Promise.all([
          moderationApi.fetchAdminReports(),
          moderationApi.fetchAdminUsers(),
        ])
        setAdminReports(allReports)
        setAdminUsers(allUsers)
      }
    } catch (error) {
      setErrorMessage(error.message)
    }
  }, [isAdmin])

  useEffect(() => {
    loadModerationData()
  }, [loadModerationData])

  const handleSubmitReport = async (event) => {
    event.preventDefault()
    setErrorMessage('')
    setFeedbackMessage('')
    try {
      await moderationApi.createReport({
        reported_user_id: Number(reportedUserId),
        reason,
        message_content: messageContent,
      })
      setReportedUserId('')
      setReason('')
      setMessageContent('')
      setFeedbackMessage('Report submitted to administrators.')
      await loadModerationData()
    } catch (error) {
      setErrorMessage(error.message)
    }
  }

  const handleReviewReport = async (reportId, nextStatus) => {
    setErrorMessage('')
    try {
      await moderationApi.reviewReport(reportId, { status: nextStatus })
      await loadModerationData()
    } catch (error) {
      setErrorMessage(error.message)
    }
  }

  const handleToggleSuspension = async (targetUser) => {
    setErrorMessage('')
    try {
      if (targetUser.status === SUSPENDED_STATUS) {
        await moderationApi.restoreUser(targetUser.id)
      } else {
        await moderationApi.suspendUser(targetUser.id)
      }
      await loadModerationData()
    } catch (error) {
      setErrorMessage(error.message)
    }
  }

  return (
    <div>
      {errorMessage && <div className="alert-error">{errorMessage}</div>}
      {feedbackMessage && <div className="alert-success">{feedbackMessage}</div>}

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
              onChange={(event) => setReportedUserId(event.target.value)}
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
              onChange={(event) => setReason(event.target.value)}
              placeholder="Describe the misconduct..."
            />
          </div>
          <div className="form-group">
            <label htmlFor="rep-msg">Message Snapshot (optional)</label>
            <input
              id="rep-msg"
              value={messageContent}
              onChange={(event) => setMessageContent(event.target.value)}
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
              {myReports.map((report) => (
                <tr key={report.id}>
                  <td>#{report.id}</td>
                  <td>{report.reported_username}</td>
                  <td>{report.reason}</td>
                  <td>
                    <span className="badge">{report.status}</span>
                  </td>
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
                {adminReports.map((report) => (
                  <tr key={report.id}>
                    <td>#{report.id}</td>
                    <td>{report.reporter_username}</td>
                    <td>
                      {report.reported_username} ({report.reported_user_status})
                    </td>
                    <td>{report.reason}</td>
                    <td>
                      <span className="badge">{report.status}</span>
                    </td>
                    <td className="row-actions">
                      <button
                        type="button"
                        className="btn btn-secondary"
                        onClick={() => handleReviewReport(report.id, 'ACTION_TAKEN')}
                      >
                        Action Taken
                      </button>
                      <button
                        type="button"
                        className="btn btn-secondary"
                        onClick={() => handleReviewReport(report.id, 'DISMISSED')}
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
                {adminUsers.map((managedUser) => (
                  <tr key={managedUser.id}>
                    <td>{managedUser.id}</td>
                    <td>{managedUser.username}</td>
                    <td>{managedUser.role}</td>
                    <td>{managedUser.rating}</td>
                    <td>
                      <span
                        className={`badge ${
                          managedUser.status === ACTIVE_STATUS ? 'badge-active' : 'badge-suspended'
                        }`}
                      >
                        {managedUser.status}
                      </span>
                    </td>
                    <td>
                      {managedUser.id !== user.id && (
                        <button
                          type="button"
                          className={`btn ${
                            managedUser.status === ACTIVE_STATUS ? 'btn-danger' : 'btn-secondary'
                          }`}
                          onClick={() => handleToggleSuspension(managedUser)}
                        >
                          {managedUser.status === ACTIVE_STATUS ? 'Suspend' : 'Restore'}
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
